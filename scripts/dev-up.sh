#!/usr/bin/env bash
# dev-up.sh - start the centre (core and command edge), the ambulances and, on
# request, a hospital. Creates the database tables the first time.
#
# Usage:
#   ./scripts/dev-up.sh                 # the centre and 1 ambulance
#   HOSPITAL=1 ./scripts/dev-up.sh      # also a hospital, named edge-hosp
#   RESPONDERS=3 ./scripts/dev-up.sh    # 3 ambulances, named edge-resp-1..3
#   HOLD_UNTIL_FINISHED=true ./scripts/dev-up.sh   # ambulances hold each record
#                                       # until the crew has finished it
#   BUILD=1 ./scripts/dev-up.sh         # rebuild the images first; without this,
#                                       # Compose reuses images of older code
#
# Run it again with other settings to change a running stack; the data stays.
# Every node joins the network rescue-ois-net, so the nodes find each other by name.

set -euo pipefail

RESPONDERS="${RESPONDERS:-1}"
NETWORK_NAME="rescue-ois-net"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# edge NAME ROLE OPS_API_PORT SYNCD_PORT COMMAND_PEER_URL [arguments for "compose up"]
edge() {
    local name="$1" role="$2" ops_port="$3" syncd_port="$4" peer="$5"
    shift 5
    cd "$ROOT/edge"
    EDGE_ROLE="$role" \
    COMPOSE_PROJECT_NAME="$name" \
    COMMAND_PEER_URL="$peer" \
    CORE_BASE_URL="http://sync-api.core:8000" \
    OPS_API_PORT="$ops_port" \
    SYNCD_PORT="$syncd_port" \
    docker compose -p "$name" up -d "$@"
}

start() {
    cd "$ROOT/core"
    SYNC_API_PORT="${SYNC_API_PORT:-18000}" docker compose -p core up -d "$@"
    edge edge-cmd command "${CMD_OPS_API_PORT:-18080}" "${CMD_SYNCD_PORT:-18081}" "" "$@"
    for i in $(seq 1 "$RESPONDERS"); do
        edge "edge-resp-$i" responder "$((18100 + i))" "$((18200 + i))" \
            "http://syncd.edge-cmd:8000" "$@"
    done
    if [[ "${HOSPITAL:-0}" == 1 ]]; then
        edge edge-hosp hospital "${HOSP_OPS_API_PORT:-18301}" "${HOSP_SYNCD_PORT:-18401}" "" "$@"
    fi
}

# Return only when every node answers, so the next command can use them.
wait_for() {
    local port tries
    for port in "$@"; do
        tries=0
        until curl -sf -o /dev/null "http://127.0.0.1:$port/health"; do
            tries=$((tries + 1))
            if [[ "$tries" -ge 120 ]]; then
                echo "Nothing answers on port $port. Look at the containers with: docker ps -a" >&2
                exit 1
            fi
            sleep 0.5
        done
    done
}

if ! docker network inspect "$NETWORK_NAME" >/dev/null 2>&1; then
    docker network create "$NETWORK_NAME" >/dev/null
fi

# The databases come first: the command edge's syncd stops if it starts before
# its tables exist.
echo "Starting the databases..."
start postgres
"$ROOT/scripts/run-migrations.sh"

echo "Starting the services..."
start ${BUILD:+--build}
wait_for "${SYNC_API_PORT:-18000}" "${CMD_OPS_API_PORT:-18080}" "${CMD_SYNCD_PORT:-18081}"
for i in $(seq 1 "$RESPONDERS"); do
    wait_for "$((18100 + i))" "$((18200 + i))"
done

HOSPITAL_NOTE=""
if [[ "${HOSPITAL:-0}" == 1 ]]; then
    wait_for "${HOSP_OPS_API_PORT:-18301}" "${HOSP_SYNCD_PORT:-18401}"
    HOSPITAL_NOTE=" and the hospital (http://127.0.0.1:${HOSP_OPS_API_PORT:-18301})"
fi
echo "Up: the centre, $RESPONDERS ambulance(s) (http://127.0.0.1:18101 is the first)$HOSPITAL_NOTE."
