#!/usr/bin/env python3
"""Create a small subset of a JSONL file for smoke testing."""

import argparse
import itertools


def main():
    parser = argparse.ArgumentParser(description="Create smoke-test subset of JSONL")
    parser.add_argument("input", help="Input JSONL")
    parser.add_argument("output", help="Output JSONL subset")
    parser.add_argument("n", type=int, default=100, nargs="?", help="Number of lines (default: 100)")
    args = parser.parse_args()

    count = 0
    with open(args.input, "r", encoding="utf-8") as fin, open(args.output, "w", encoding="utf-8") as fout:
        for line in itertools.islice(fin, args.n):
            fout.write(line)
            count += 1

    print(f"Wrote {count} lines to {args.output}")


if __name__ == "__main__":
    main()
