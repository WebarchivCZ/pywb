#!/usr/bin/env bash
set -euo pipefail

if (( $# != 0 )); then
    echo "Usage: $0" >&2
    exit 2
fi

script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
output="$script_dir/master-whitelist.aclj"
if [[ -f "$output" ]]; then
    mv -fT -- "$output" "$output.backup"
fi

curl --fail --silent --show-error --location 'https://webarchiv.cz/seeder/source/dump' |
    "$script_dir/.venv-acl/bin/python" "$script_dir/urls-to-aclj.py" |
    LC_ALL=C.UTF-8 sort -r > "$output"

chmod 0644 "$output"
