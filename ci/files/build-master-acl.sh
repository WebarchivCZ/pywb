#!/usr/bin/env bash
set -euo pipefail

if (( $# != 0 )); then
    echo "Usage: $0" >&2
    exit 2
fi

WHITELIST_URL='https://webarchiv.cz/seeder/source/dump'
TLD_URL='https://data.iana.org/TLD/tlds-alpha-by-domain.txt'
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

# Fetch list of TLDs and use it to generate aclj file for curator access
curators_acl="$script_dir/curators.aclj"
curl --fail --silent --show-error --location "$TLD_URL" |
    "$script_dir/.venv-acl/bin/python" "$script_dir/tlds-to-curators-aclj.py" > "$curators_acl"

chmod 0644 "$output" "$curators_acl"
LC_ALL=C.UTF-8 sort -r "$output" "$curators_acl" > "$ACL_DIR/master-whitelist.aclj"
