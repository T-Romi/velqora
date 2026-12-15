#!/usr/bin/env bash
set -euo pipefail
project=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
usage='Usage: ./build.sh [output-directory]'
if [[ ${1:-} == --help || ${1:-} == -h ]]; then
    printf '%s\n' "$usage"
    exit 0
fi
[[ $# -le 1 ]] || { echo "$usage" >&2; exit 2; }
output=${1:-"$project/dist"}
if ! docker buildx version >/dev/null 2>&1; then
    echo 'Docker with the Buildx plugin is required.' >&2
    exit 1
fi
ca=${VELQORA_APT_CA:-/etc/ssl/certs/ca-certificates.crt}
[[ -r $ca ]] || { echo "APT CA bundle is unreadable: $ca" >&2; exit 1; }
mkdir -p -- "$output"
output=$(cd -- "$output" && pwd -P)
build_output=$(mktemp -d "$output/.velqora-build.XXXXXXXX")
trap 'rm -rf -- "$build_output"' EXIT
build_options=()
if [[ ${VELQORA_FRESH_APT:-0} == 1 ]]; then
    build_options=(--no-cache-filter panel-build,monitor-build,desktop)
fi
docker buildx build --progress=plain --platform=linux/amd64 \
    --secret "id=apt_ca,src=$ca" \
    --output "type=local,dest=$build_output" "${build_options[@]}" "$project"
(cd "$build_output"; sha256sum -c SHA256SUMS)
for artifact in velqora-lxqt-debian13-amd64.iso SHA256SUMS boot-catalog.txt; do
    mv -fT -- "$build_output/$artifact" "$output/$artifact"
done
printf 'ISO: %s/velqora-lxqt-debian13-amd64.iso\n' "$output"
