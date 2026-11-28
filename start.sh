#!/bin/bash
set -euo pipefail
umask 077

: "${SB_FOLDER:=/data}"
: "${SB_ADMIN_USERNAME:=robin}"
: "${PUID:=1000}"
: "${PGID:=1000}"
export SB_FOLDER PUID PGID
if ! mountpoint -q "$SB_FOLDER"; then
    echo 'Mount a persistent volume at SB_FOLDER before starting.' >&2
    exit 1
fi

# Provision offline, before the server can accept any network request.
# On subsequent starts the volume, including changed passwords, is authoritative.
if [[ ! -f "$SB_FOLDER/users.json" ]]; then
    : "${SB_ADMIN_PASSWORD:?Set SB_ADMIN_PASSWORD before the first start}"
    if (( ${#SB_ADMIN_PASSWORD} < 24 )); then
        echo 'SB_ADMIN_PASSWORD must contain at least 24 characters.' >&2
        exit 1
    fi
    public_url="${PUBLIC_URL:-}"
    if [[ -z "$public_url" && -n "${RAILWAY_PUBLIC_DOMAIN:-}" ]]; then
        public_url="https://${RAILWAY_PUBLIC_DOMAIN}"
    fi
    jq -n --arg url "$public_url" '{
        primaryUrl: (if $url == "" then null else $url end),
        serverName: "Notes",
        mcp: true,
        runtimeApi: false
    }' > "$SB_FOLDER/server.json"
    cat > "$SB_FOLDER/spaces.json" <<'JSON'
{
  "notes": {
    "name": "Notes",
    "folder": "spaces/notes",
    "binding": { "prefix": "/" },
    "access": "none",
    "indexPage": "Accueil",
    "shell": { "enabled": false },
    "revisions": "managed"
  }
}
JSON
    mkdir -p "$SB_FOLDER/spaces/notes"
    cp -R /opt/silverbullet-seed/. "$SB_FOLDER/spaces/notes/"
    /silverbullet setup "$SB_FOLDER" --admin "$SB_ADMIN_USERNAME:$SB_ADMIN_PASSWORD"
    chown -R "$PUID:$PGID" "$SB_FOLDER"
fi

[[ -s "$SB_FOLDER/server.json" && -s "$SB_FOLDER/spaces.json" ]] || {
    echo 'Incomplete data folder: restore its configuration before starting.' >&2
    exit 1
}
# Do not pass the bootstrap password to the running application.
unset SB_ADMIN_PASSWORD SB_ADMIN_USERNAME
exec /docker-entrypoint.sh "$@"
