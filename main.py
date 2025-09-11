#!/usr/bin/env python3

import argparse

from tests import keys as registry_keys
from tests import run_tests_all, run_tests_for


def _norm_key(s: str) -> str:
    return s.strip().lower()


def main() -> int:
    valid_keys = registry_keys()
    parser = argparse.ArgumentParser(description="Run homework tests.")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run every registered test.",
    )
    parser.add_argument(
        "keys",
        nargs="*",
        type=_norm_key,
        choices=valid_keys,
        metavar="KEY",
        help="Homework keys to run (e.g., hw1 hw2).",
    )
    args = parser.parse_args()

    if args.all:
        ok = run_tests_all()
    elif args.keys:
        ok = True
        for key in args.keys:
            ok = run_tests_for(key) and ok
    else:
        parser.print_usage()
        return 2  # improper usage

    if ok:
        print("All tests passed.")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
