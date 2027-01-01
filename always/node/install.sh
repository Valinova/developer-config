#!/usr/bin/env bash
# Installs this folder's Node setup on the machine, or with --check reports how the machine differs from it. Nothing
# installed points back into the repo; run it again to take a change made here.
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
home="$HOME/.local/share/node"
bin="$HOME/.local/bin"
agent="$HOME/Library/LaunchAgents/local.update-node.plist"
units="$HOME/.config/systemd/user"
mac=false
[ "$(uname -s)" = Darwin ] && mac=true

keys=$(mktemp)
trap 'rm -f "$keys"' EXIT
gpg --batch --yes --dearmor --output "$keys" "$src/release-keys.asc"

check() {
  local bad=0 t pair
  problem() { echo "PROBLEM: $*"; bad=1; }
  local pairs=("$src/update-node.sh:$home/update-node.sh" "$src/node-launcher:$home/node-launcher" "$keys:$home/release-keys.gpg")
  if $mac; then pairs+=("$src/local.update-node.plist:$agent")
  else pairs+=("$src/update-node.service:$units/update-node.service" "$src/update-node.timer:$units/update-node.timer"); fi
  for pair in "${pairs[@]}"; do
    [ ! -L "${pair#*:}" ] && cmp -s "${pair%%:*}" "${pair#*:}" || problem "${pair#*:} differs from the repo: run install.sh"
  done
  for t in node npm npx; do
    [ "$(readlink "$bin/$t" || true)" = "$home/node-launcher" ] || problem "$bin/$t is not the launcher"
    [ "$(command -v $t || true)" = "$bin/$t" ] || problem "$t resolves to '$(command -v $t || true)': put $bin first on PATH"
  done
  for t in "$home"/[0-9]*; do [ -x "$t/bin/node" ] && echo "Node ${t##*/}: $("$t/bin/node" -v)" || problem "$t has no Node"; done
  if $mac; then launchctl print "gui/$(id -u)/local.update-node" >/dev/null 2>&1 || problem "the daily job is not loaded"
  else systemctl --user is-enabled --quiet update-node.timer 2>/dev/null || problem "the daily timer is not enabled"; fi
  for t in "$HOME/.nvm/versions/node" /opt/homebrew/opt/node /usr/local/opt/node /usr/bin/node; do
    [ ! -e "$t" ] || problem "another Node is installed at $t"
  done
  [ "$bad" -eq 0 ] && echo "ok"
  return "$bad"
}

if [ "${1:-}" = --check ]; then check; exit; fi
[ $# -eq 0 ] || { echo "usage: install.sh [--check]" >&2; exit 2; }

mkdir -p "$home" "$bin" "$HOME/.local/state"
install -m 755 "$src/update-node.sh" "$src/node-launcher" "$home/"
install -m 644 "$keys" "$home/release-keys.gpg"
# The commands switch over only once both versions are in place.
"$home/update-node.sh"
for t in node npm npx; do ln -sfn "$home/node-launcher" "$bin/$t"; done

if $mac; then
  mkdir -p "${agent%/*}"
  install -m 644 "$src/local.update-node.plist" "$agent"
  launchctl bootout "gui/$(id -u)/local.update-node" 2>/dev/null && sleep 1
  launchctl bootstrap "gui/$(id -u)" "$agent"
else
  mkdir -p "$units"
  install -m 644 "$src/update-node.service" "$src/update-node.timer" "$units/"
  systemctl --user daemon-reload
  systemctl --user enable --now update-node.timer
fi
check
