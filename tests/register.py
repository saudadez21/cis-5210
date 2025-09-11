#!/usr/bin/env python3

__all__ = ["register_testcase", "run_tests_for", "run_tests_all", "keys"]

from collections.abc import Callable
from dataclasses import dataclass

from . import ui

TestFunc = Callable[[], bool]


@dataclass(frozen=True)
class TestCase:
    idx: str
    name: str
    func: TestFunc


_REGISTRY: dict[str, list[TestCase]] = {}


def register_testcase(
    *,
    hw_keys: list[str],
    test_idx: str,
    test_name: str,
) -> Callable[[TestFunc], TestFunc]:
    """
    Decorator to register a test function under one or more homework keys.
    """
    if not hw_keys:
        raise ValueError("hw_key must be a non-empty list of strings")
    norm_keys = [k.strip().lower() for k in hw_keys]

    def decorator(fn: TestFunc) -> TestFunc:
        tc = TestCase(idx=test_idx, name=test_name, func=fn)
        for k in norm_keys:
            _REGISTRY.setdefault(k, []).append(tc)
        return fn

    return decorator


def keys() -> list[str]:
    """All keys that currently have registered tests."""
    return sorted(_REGISTRY.keys())


def run_tests_for(key: str) -> bool:
    """
    Run tests for a specific key.

    :return: True only if at least one test ran and all passed.
    """
    tcs = _REGISTRY.get(key.strip().lower(), [])
    if not tcs:
        return False  # nothing ran -> treat as failure

    ui.hw_header(key, len(tcs))

    all_ok = True
    for tc in sorted(tcs, key=lambda x: (x.idx, x.name)):
        ui.testcase_header(tc.idx, tc.name)
        try:
            result = tc.func()
        except Exception as e:
            ui.print_error(f"Q{tc.idx}. {tc.name}", e)
            result = False
        all_ok = all_ok and result
        ui.testcase_divider()

    ui.hw_footer(key, all_ok)
    return all_ok


def run_tests_all() -> bool:
    """
    Run every unique registered test once.

    :return: True only if all passed.
    """
    ks = keys()
    ui.suite_header(ks)
    ok = True
    for i, k in enumerate(ks):
        if i > 0:
            ui.hw_divider_between_keys()
        ok = run_tests_for(k) and ok
    ui.suite_footer(ok)
    return ok
