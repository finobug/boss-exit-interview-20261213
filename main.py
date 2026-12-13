#!/usr/bin/env python3
"""Boss Exit Interview entry."""
import os, sys
TEXT = "Thanks for moving my 1:1 to 6 p.m. Friday again — I've started calling it my exit interview, just with worse catering."
LIMIT = 200
def main():
    assert 1 <= len(TEXT) <= LIMIT
    dest = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.txt"
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="\n") as h:
        h.write(TEXT + "\n")
if __name__ == "__main__":
    main()
