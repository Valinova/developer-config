#!/usr/bin/env bash
# Keeps exactly one Node per major below: the newest release at least 48 h old, signed by a Node release key. Runs
# daily from the copy install.sh put in ~/.local/share/node, never from the repo: a pull must not change what runs.
set -euo pipefail
majors="24 26"

home="$HOME/.local/share/node"
dist=https://nodejs.org/dist
mkdir -p "$home/versions"
tmp=$(mktemp -d "$home/.download.XXXXXX")

on_exit() {
  local code=$?
  rm -rf "$tmp"
  [ "$code" -eq 0 ] && return
  echo "$(date '+%F %T') FAILED ($code); nothing unverified was installed" >&2
  if command -v osascript >/dev/null; then
    osascript -e 'display notification "See ~/.local/state/update-node.log" with title "Node update failed"' || true
  fi
}
trap on_exit EXIT

# Without lsof a version still running would look idle and be deleted.
for tool in curl gpgv lsof tar; do
  command -v "$tool" >/dev/null || { echo "$tool is missing (SETUP.md, Node)" >&2; exit 1; }
done

case "$(uname -s)" in Darwin) os=darwin ;; Linux) os=linux ;; *) echo "unsupported system" >&2; exit 1 ;; esac
case "$(uname -m)" in arm64 | aarch64) arch=arm64 ;; x86_64) arch=x64 ;; *) echo "unsupported CPU" >&2; exit 1 ;; esac

# Retries cover a run at login, before the network is up.
fetch() { curl -fsS --proto '=https' --retry 6 --retry-delay 10 --retry-all-errors --connect-timeout 20 "$@"; }
sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }

install_version() {
  local version=$1 name="node-$1-$os-$arch" expected
  fetch -o "$tmp/sums.asc" "$dist/$version/SHASUMS256.txt.asc"
  # Only the text the signature covers is written out; the checksum is read from that, never from the site's page.
  gpgv --quiet --keyring "$home/release-keys.gpg" --output - "$tmp/sums.asc" >"$tmp/sums" 2>"$tmp/gpgv" || {
    cat "$tmp/gpgv" >&2
    echo "$version is not signed by a key in release-keys.gpg. A new signer is listed in github.com/nodejs/node#release-keys" >&2
    return 1
  }
  expected=$(awk -v f="$name.tar.gz" '$2 == f { print $1 }' "$tmp/sums")
  fetch -o "$tmp/$name.tar.gz" "$dist/$version/$name.tar.gz"
  [ -n "$expected" ] && [ "$(sha256 "$tmp/$name.tar.gz")" = "$expected" ] || {
    echo "$name.tar.gz does not match its signed checksum" >&2
    return 1
  }
  tar -xzf "$tmp/$name.tar.gz" -C "$tmp"
  [ "$("$tmp/$name/bin/node" -v)" = "$version" ]
  mv "$tmp/$name" "$home/versions/$version"
}

# The index gives only a day, so three days back is what guarantees 48 h.
cutoff=$(date -u -v-3d +%F 2>/dev/null || date -u -d '3 days ago' +%F)
index=$(fetch "$dist/index.tab")

keep=" "
for major in $majors; do
  version=$(awk -v m="v$major." -v c="$cutoff" 'index($1, m) == 1 && $2 <= c && !v { v = $1 } END { print v }' <<<"$index")
  [[ "$version" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "no Node $major release found" >&2; exit 1; }
  [ -d "$home/versions/$version" ] || install_version "$version"
  if [ "$(readlink "$home/$major" || true)" != "versions/$version" ]; then
    ln -sfn "versions/$version" "$home/$major"
    echo "$(date '+%F %T') Node $major is now $version"
  fi
  keep="$keep$version "
done

for dir in "$home"/versions/*; do
  version=${dir##*/}
  case "$keep" in *" $version "*) continue ;; esac
  globals=$(find "$dir/lib/node_modules" -mindepth 1 -maxdepth 1 ! -name npm ! -name corepack)
  if [ -n "$globals" ]; then
    echo "$version holds global packages; move them to 'pnpm add -g' and delete them:" "$globals" >&2
    exit 1
  fi
  if lsof -t -- "$dir/bin/node" >/dev/null 2>&1; then
    echo "$(date '+%F %T') $version is still running; removing it on the next run"
    continue
  fi
  rm -rf "$dir"
  echo "$(date '+%F %T') removed $version"
done
