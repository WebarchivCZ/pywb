#!/usr/bin/env bash
set -euo pipefail

if (( $# != 0 )); then
    echo "Usage: $0" >&2
    exit 2
fi

WHITELIST_URL='https://webarchiv.cz/seeder/source/dump'
ACL_DIR='/mnt/index/master-acl'

script_dir=$(cd -- "$(dirname -- "$0")" && pwd)
output="$script_dir/master-whitelist.aclj"
if [[ -f "$output" ]]; then
    mv -fT -- "$output" "$output.backup"
fi

# Fetch raw whitelist, transform and sort in reverse order
curl --fail --silent --show-error --location "$WHITELIST_URL" |
    "$script_dir/.venv-acl/bin/python" "$script_dir/urls-to-aclj.py" |
    LC_ALL=C.UTF-8 sort -r > "$output"

chmod 0644 "$output"

# Copy the whitelist file to expected path
cp "$output" "$ACL_DIR"

# Copy the curator rules to expected path
curators_acl="$script_dir/curators.aclj"
cp "$curators_acl" "$ACL_DIR"