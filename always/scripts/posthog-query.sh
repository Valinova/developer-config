#!/bin/sh
# Read-only HogQL against the shared PostHog project.
#
#   doppler run -c dev -- posthog-query.sh "select event, count() from events group by event"
#   doppler run -c dev -- posthog-query.sh health [app]     # last 7 days by app, environment and event
#
# Needs POSTHOG_READONLY (a personal API key with query:read) in the environment; never prints it.
# POSTHOG_API_HOST overrides the API host (the ingestion host is a different one).
set -eu

: "${POSTHOG_READONLY:?POSTHOG_READONLY is not set; run through doppler run -c dev --}"
host="${POSTHOG_API_HOST:-us.posthog.com}"

if [ "${1:-}" = "health" ]; then
  filter=""
  if [ -n "${2:-}" ]; then
    case "$2" in *[!a-z0-9_-]*) echo "app must be a plain name" >&2; exit 2 ;; esac
    filter="and properties.app = '$2'"
  fi
  # Rows with no app or an unexpected app_env are the ones to look at: untagged senders, or a dev run that leaked.
  query="select properties.app as app, properties.app_env as app_env, event, count() as events, count(distinct distinct_id) as people, countIf(properties.\$session_id is null) as no_session, max(timestamp) as last_seen from events where timestamp > now() - interval 7 day $filter group by app, app_env, event order by app, app_env, events desc limit 500"
else
  query="${1:?usage: posthog-query.sh \"<hogql>\" | health [app]}"
fi

body=$(python3 -I -c 'import json,sys; print(json.dumps({"query": {"kind": "HogQLQuery", "query": sys.argv[1]}}))' "$query")

curl -sS -m 120 -X POST "https://$host/api/projects/@current/query/" \
  -H "Authorization: Bearer $POSTHOG_READONLY" -H "Content-Type: application/json" -d "$body" |
  python3 -I -c '
import json, sys
reply = json.load(sys.stdin)
if "results" not in reply:
    sys.exit("PostHog refused the query: " + str(reply.get("detail", reply))[:600])
print("\t".join(map(str, reply.get("columns", []))))
for row in reply["results"]:
    print("\t".join(map(str, row)))
'
