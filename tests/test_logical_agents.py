import subprocess
import sys
from os import environ, pathsep
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
STARTER_DIR = ROOT / "homeworks" / "logical_agents"
LOCAL_DIR = ROOT / "local_homeworks" / "logical_agents"
SCENARIO_RUNNER = Path(__file__).with_name("wampa_scenario.py").resolve()
STEP_LIMIT = 1000
TIMEOUT_SECONDS = 15


def run_wampa_check(name: str) -> None:
    # The simulator imports its sibling files as top-level modules.
    child_env = {
        **environ,
        "PYTHONPATH": pathsep.join((str(LOCAL_DIR), str(STARTER_DIR))),
        "PYTHONIOENCODING": "utf-8",
    }
    work_dir = LOCAL_DIR if (LOCAL_DIR / "agent.py").is_file() else STARTER_DIR
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCENARIO_RUNNER),
                name,
                str(STEP_LIMIT),
            ],
            cwd=work_dir,
            env=child_env,
            capture_output=True,
            encoding="utf-8",
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(
            f"{name} timed out after {TIMEOUT_SECONDS} seconds.",
            pytrace=False,
        )
    assert result.returncode == 0, result.stderr.strip() or result.stdout


def test_handout_adjacency_and_models() -> None:
    run_wampa_check("handout")


@pytest.mark.parametrize("scenario", ["S1", "S2", "S3", "S4", "S5", "S6"])
def test_rescue_luke_and_climb_out(scenario: str) -> None:
    run_wampa_check(scenario)
