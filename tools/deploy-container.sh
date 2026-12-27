#!/usr/bin/env bash
# Upgrade an existing bind-mounted installation from the checked-out commit.
set -euo pipefail
cd "$(dirname "$0")/.."
container=${1:?Supply the Home Assistant container name}
config=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/config"}}{{.Source}}{{end}}{{end}}' "$container")
image=$(docker inspect -f '{{.Image}}' "$container")
component=custom_components/matter_wifi_manager
dest=$config/$component
[[ -n "$config" && -f "$dest/manifest.json" && ! -L "$dest" ]]
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
git archive HEAD | tar -xf - -C "$work"
docker run --rm --network none --read-only --tmpfs /tmp --entrypoint python3 \
    -v "$work:/test:ro" -w /test "$image" -B check_ha.py
mkdir -p "$HOME/backups"
backup=$(mktemp -d "$HOME/backups/matter-wifi-manager-$(date +%Y%m%d-%H%M%S)-XXXXXX")
cp -a "$dest" "$backup/"
diff -qr "$dest" "$backup/matter_wifi_manager"
echo "Backup verified: $backup"
stage=$(mktemp -d "$config/custom_components/.mwm-XXXXXX")
cp -a "$work/$component" "$stage/new"
diff -qr "$work/$component" "$stage/new"
mv "$dest" "$stage/previous"
if ! mv "$stage/new" "$dest" || ! diff -qr "$work/$component" "$dest"; then
    if [[ -d "$dest" ]]; then mv "$dest" "$stage/failed"; fi
    mv "$stage/previous" "$dest"
    echo "Installation failed. Previous files restored."
    exit 1
fi
echo "Installed files verified"
# HA may own bytecode directories. Cleanup must not interrupt activation.
if ! rm -rf -- "$stage/previous" || ! rmdir "$stage"; then
    echo "Warning: leftover staging files at $stage. Continuing with restart." >&2
fi
docker restart -t 60 "$container"
docker inspect -f 'Status={{.State.Status}}' "$container"
