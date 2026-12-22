#!/usr/bin/env bash
# run-migrations.sh - create the tables in every running database that has none:
# core-postgres-1 (core/db/migrations) and edge-*-postgres-1 (edge/db/migrations).
# dev-up.sh runs this, so you rarely need it yourself.

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# migrate CONTAINER DATABASE FOLDER NEWEST_TABLE
migrate() {
    local container="$1" db="$2" folder="$3" newest="$4"
    # Over TCP, because the image's temporary first-start server only listens on
    # the socket. A check through the socket could answer too early.
    local tries=0
    until docker exec "$container" pg_isready -q -h 127.0.0.1 -U postgres -d "$db"; do
        tries=$((tries + 1))
        if [[ "$tries" -ge 90 ]]; then
            echo "$container did not become ready" >&2
            return 1
        fi
        sleep 1
    done
    if [[ "$(docker exec "$container" psql -U postgres "$db" -tAc \
        "SELECT to_regclass('$newest') IS NOT NULL")" == t ]]; then
        return 0
    fi
    echo "Creating the tables in $container..."
    # One transaction, so a failure leaves no half-made database behind.
    if ! cat "$folder"/*.sql | docker exec -i "$container" \
        psql -q -1 -U postgres "$db" -v ON_ERROR_STOP=1 >/dev/null; then
        echo "Could not create the tables in $container. If it has tables from an older version," \
            "run ./scripts/dev-down.sh first; that deletes the test data." >&2
        return 1
    fi
}

found=0
while IFS= read -r container; do
    case "$container" in
        core-postgres-1)
            found=1
            migrate "$container" rescue_ois "$ROOT/core/db/migrations" master.command_epoch
            ;;
        edge-*-postgres-1)
            found=1
            migrate "$container" rescue_ois_edge "$ROOT/edge/db/migrations" hospital.records
            ;;
    esac
done < <(docker ps --format '{{.Names}}')

if [[ "$found" -eq 0 ]]; then
    echo "No database is running. Start the prototype with ./scripts/dev-up.sh" >&2
    exit 1
fi
