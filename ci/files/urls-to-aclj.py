#!/usr/bin/env python3
"""Convert one UTF-8 URL per line to a pywb public allow rule."""

import json
import sys

from surt import surt


def main():
    for number, line in enumerate(sys.stdin.buffer, start=1):
        try:
            url = line.decode("utf-8").strip()
            if not url:
                continue
            key = surt(url)
            if not key or any(char.isspace() for char in key):
                raise ValueError("invalid SURT key")
        except (ValueError, TypeError) as error:
            sys.exit(f"Invalid URL on line {number}: {error}")

        print(f"{key} - {json.dumps({'access': 'allow', 'url': url})}")


if __name__ == "__main__":
    main()
