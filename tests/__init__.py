#!/usr/bin/env python3

__all__ = ["run_tests_for", "run_tests_all", "keys"]

from . import (
    test_hw1,  # noqa: F401
    test_hw2,  # noqa: F401
)
from .register import keys, run_tests_all, run_tests_for
