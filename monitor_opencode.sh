#!/usr/bin/env bash

set -euo pipefail

export LC_ALL=C

readonly LOG_FILE="./monitor_opencode.log"
readonly DISK_ALERT_THRESHOLD=85
readonly REQUIRED_COMMANDS=(date uptime free df ps awk tr wc)

for command_name in "${REQUIRED_COMMANDS[@]}"; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        printf '[ERROR] Brak wymaganej komendy: %s\n' "$command_name" >&2
        exit 2
    fi
done

timestamp="$(date --iso-8601=seconds)"
uptime_value="$(uptime -p | tr ' ' '_')"
load_average="$(awk '{ print $1 "," $2 "," $3 }' /proc/loadavg)"
ram_usage="$(free -m | awk '/^Mem:/ { print $3 "MB/" $2 "MB" }')"
root_usage="$(df -P / | awk 'END { gsub(/%/, "", $5); print $5 }')"
var_usage="$(df -P /var | awk 'END { gsub(/%/, "", $5); print $5 }')"
top_rss="$(
    ps -eo comm=,rss= --sort=-rss |
        awk 'NR <= 5 { printf "%s%s:%sKB", separator, $1, $2; separator="," }'
)"

docker_running="N/A"
if command -v docker >/dev/null 2>&1; then
    if docker_running="$(docker ps -q 2>/dev/null | wc -l | awk '{ print $1 }')"; then
        :
    else
        docker_running="ERROR"
    fi
fi

printf '%s UPTIME=%s LOAD_AVG=%s RAM=%s ROOT_USE=%s%% VAR_USE=%s%% TOP_RSS=%s DOCKER_RUNNING=%s\n' \
    "$timestamp" "$uptime_value" "$load_average" "$ram_usage" \
    "$root_usage" "$var_usage" "$top_rss" "$docker_running" >>"$LOG_FILE"

alert=0
if ((root_usage > DISK_ALERT_THRESHOLD)); then
    printf '[ALERT] Zajętość / wynosi %s%% (próg: %s%%)\n' \
        "$root_usage" "$DISK_ALERT_THRESHOLD" >&2
    alert=1
fi
if ((var_usage > DISK_ALERT_THRESHOLD)); then
    printf '[ALERT] Zajętość /var wynosi %s%% (próg: %s%%)\n' \
        "$var_usage" "$DISK_ALERT_THRESHOLD" >&2
    alert=1
fi

exit "$alert"
