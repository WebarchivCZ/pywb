#!/usr/bin/env python3
"""Build curator ACL rules from IANA's ASCII TLD list on stdin."""

import re
import sys


def main():
    prefixes = set()
    for number, line in enumerate(sys.stdin, start=1):
        label = line.strip()
        if not label or label.startswith("#"):
            continue
        if not re.fullmatch(r"[A-Za-z](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label):
            sys.exit(f"Invalid IANA TLD on line {number}: {label!r}")
        prefixes.add(label.lower() + ",")

    if not prefixes:
        sys.exit("The IANA list contained no TLDs")

    # IPv4 SURTs start with the last octet followed by a comma.
    prefixes.update(f"{octet}," for octet in range(256))
    for prefix in sorted(prefixes, reverse=True):
        print(prefix + ' - {"access": "allow", "user": "curator"}')


if __name__ == "__main__":
    main()
