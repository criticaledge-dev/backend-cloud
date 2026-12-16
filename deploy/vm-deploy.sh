#!/usr/bin/env bash
set -euo pipefail

if [[ ! "${IMAGE:-}" =~ ^ghcr\.io/[a-z0-9_./-]+@sha256:[0-9a-f]{64}$ ||
      ! "${VM_APP_PORT:-}" =~ ^[1-9][0-9]{0,4}$ || "$VM_APP_PORT" -gt 65535 ]]; then
    echo 'Expected a GHCR digest reference and a valid application port.' >&2
    exit 1
fi
: "${DJANGO_ALLOWED_HOSTS:?Missing Django allowed hosts}"
: "${DJANGO_SECRET_KEY:?Missing Django secret key}"

name=backend-cloud
backup=backend-cloud-rollback
if docker container inspect "$backup" >/dev/null 2>&1; then
    echo "Restore or remove $backup before retrying the deployment." >&2
    exit 1
fi
docker pull "$IMAGE"

previous=false
candidate=false
rollback() {
    result=$?
    if (( result != 0 )); then
        if [[ "$candidate" == true ]]; then
            docker logs --tail 100 "$name" >&2 || true
            docker rm --force "$name" >/dev/null 2>&1 || true
        fi
        if [[ "$previous" == true ]]; then
            docker rename "$backup" "$name" && docker start "$name" || true
        fi
    fi
}
trap rollback EXIT

if docker container inspect "$name" >/dev/null 2>&1; then
    docker rename "$name" "$backup"
    previous=true
    docker stop "$backup"
fi

candidate=true
docker run --detach --restart unless-stopped --name "$name" \
    --publish "$VM_APP_PORT:8000" \
    --env DJANGO_SECRET_KEY --env DJANGO_ALLOWED_HOSTS --env DJANGO_DEBUG=0 \
    "$IMAGE"

for attempt in {1..20}; do
    if response="$(curl --silent --fail --max-time 2 --write-out '\n%{http_code}' "http://127.0.0.1:$VM_APP_PORT/health/")" &&
      [[ "${response##*$'\n'}" == 200 && "${response%$'\n'*}" =~ ^\{[[:space:]]*\"status\"[[:space:]]*:[[:space:]]*\"ok\"[[:space:]]*\}$ ]]; then
        if [[ "$previous" == true ]]; then
            docker rm "$backup"
        fi
        echo "Deployment healthy: $IMAGE"
        exit 0
    fi
    sleep 2
done

echo 'Deployment failed: /health/ did not return HTTP 200 with status ok.' >&2
exit 1
