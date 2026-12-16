#!/usr/bin/env bash
set -euo pipefail

: "${IMAGE:?Missing published digest}" "${VM_HOST:?Configure VM_HOST}" "${VM_USER:?Configure VM_USER}"
: "${VM_SSH_PRIVATE_KEY:?Configure VM_SSH_PRIVATE_KEY}"
: "${VM_SSH_KNOWN_HOSTS:?Configure VM_SSH_KNOWN_HOSTS}"
: "${DJANGO_SECRET_KEY:?Configure DJANGO_SECRET_KEY}"
: "${DJANGO_ALLOWED_HOSTS:?Configure DJANGO_ALLOWED_HOSTS}"
VM_SSH_PORT="${VM_SSH_PORT:-22}"
VM_APP_PORT="${VM_APP_PORT:-8000}"

if [[ ! "$VM_HOST" =~ ^[a-zA-Z0-9][a-zA-Z0-9.:-]*$ ||
      ! "$VM_USER" =~ ^[a-zA-Z_][a-zA-Z0-9_-]*$ ||
      ! "$VM_SSH_PORT" =~ ^[1-9][0-9]{0,4}$ || "$VM_SSH_PORT" -gt 65535 ]]; then
    echo 'Invalid VM host, user, or SSH port.' >&2
    exit 1
fi

umask 077
ssh_dir="$(mktemp -d)"
trap 'rm -f "$ssh_dir/key" "$ssh_dir/known_hosts"; rmdir "$ssh_dir"' EXIT
printf '%s\n' "$VM_SSH_PRIVATE_KEY" | tr -d '\r' > "$ssh_dir/key"
printf '%s\n' "$VM_SSH_KNOWN_HOSTS" | tr -d '\r' > "$ssh_dir/known_hosts"

{
    printf 'export IMAGE=%q VM_APP_PORT=%q DJANGO_ALLOWED_HOSTS=%q DJANGO_SECRET_KEY=%q\n' \
        "$IMAGE" "$VM_APP_PORT" "$DJANGO_ALLOWED_HOSTS" "$DJANGO_SECRET_KEY"
    cat deploy/vm-deploy.sh
} | ssh -T -o BatchMode=yes -o ConnectTimeout=15 -o IdentitiesOnly=yes \
    -o StrictHostKeyChecking=yes -o UserKnownHostsFile="$ssh_dir/known_hosts" \
    -o GlobalKnownHostsFile=/dev/null -i "$ssh_dir/key" \
    -p "$VM_SSH_PORT" -l "$VM_USER" "$VM_HOST" 'bash -s'
