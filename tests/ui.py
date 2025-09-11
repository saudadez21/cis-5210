#!/usr/bin/env python3

from collections.abc import Iterable
from typing import Any


def _rule(char: str = "=", width: int = 60) -> str:
    return char * width


def _label(status: str) -> str:
    return f"[{status}]"


def suite_header(keys: Iterable[str]) -> None:
    ks = list(keys)
    print(_rule("="))
    print("Test Suite")
    print(_rule("-"))
    print(f"Keys to run: {', '.join(ks) if ks else '(none)'}")
    print(_rule("="))


def suite_footer(all_ok: bool) -> None:
    print(_rule("="))
    print("SUITE:", "PASS" if all_ok else "FAIL")
    print(_rule("="))
    print()


def hw_header(key: str, count: int) -> None:
    print(_rule("="))
    print(f"Homework Key: {key}  ({count} testcase{'s' if count != 1 else ''})")
    print(_rule("-"))


def hw_footer(key: str, all_ok: bool) -> None:
    print(_rule("-"))
    print("OVERALL:", "PASS" if all_ok else "FAIL")
    print(_rule("="))
    print()


def hw_divider_between_keys() -> None:
    print()


def testcase_header(idx: str, name: str) -> None:
    print(f"Q{idx}. {name}")


def testcase_divider() -> None:
    print()


def print_pass(name: str) -> None:
    print(f"{_label('PASS')} {name}")


def print_fail(name: str, expected: Any, got: Any) -> None:
    print(f"{_label('FAIL')} {name}")
    print(f"       expected: {expected!r}")
    print(f"       got     : {got!r}")


def print_error(name: str, exc: Exception) -> None:
    print(f"{_label('ERROR')} {name} raised {type(exc).__name__}: {exc}")
