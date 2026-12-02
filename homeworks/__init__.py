#!/usr/bin/env python3

from pathlib import Path

local_homeworks = Path(__file__).resolve().parents[1] / "local_homeworks"


def use_local_homework(package: str, package_path: list[str]) -> None:
    """Search the corresponding local assignment folder first."""
    homework = package.rsplit(".", 1)[-1]
    package_path.insert(0, str(local_homeworks / homework))
