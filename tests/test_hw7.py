import random
import subprocess
import sys
from collections.abc import Hashable, Mapping
from importlib.util import find_spec
from math import isclose
from os import environ, pathsep
from pathlib import Path

import pytest

from homeworks.homework7.agents import (
    ApproximateQAgent,
    QLearningAgent,
    question3,
)

from .gridworld_fixtures import BOOK, Action, Gridworld, State


class ToyGame:
    def get_actions(self, state: str) -> set[str]:
        return {"start": {"left", "right"}, "next": {"exit"}}.get(state, set())


def test_unseen_and_terminal_states() -> None:
    agent = QLearningAgent(ToyGame(), 0.5, 0.5, 0.0)
    assert agent.get_q_value("start", "left") == 0
    assert agent.get_value("terminal") == 0
    assert agent.get_best_policy("terminal") is None
    assert agent.get_action("terminal") is None

    agent.update("start", "left", "terminal", -4.0)
    assert agent.get_q_value("start", "left") == -2.0
    assert agent.get_value("start") == 0
    assert agent.get_best_policy("start") == "right", "Unseen action has Q=0"
    agent.update("start", "right", "terminal", -2.0)
    assert (
        agent.get_value("start") == -1.0
    ), "All legal actions have negative Q"


def test_discounted_update() -> None:
    agent = QLearningAgent(ToyGame(), 0.5, 0.5, 0.0)
    agent.update("next", "exit", "terminal", 8.0)
    assert isclose(agent.get_q_value("next", "exit"), 4.0)
    agent.update("start", "left", "next", 1.0)
    assert isclose(agent.get_q_value("start", "left"), 1.5)
    agent.update("start", "left", "next", 1.0)
    assert isclose(agent.get_q_value("start", "left"), 2.25)
    assert agent.get_q_value("start", "right") == 0


def test_book_grid_example() -> None:
    game = Gridworld(BOOK)
    agent = QLearningAgent(game, 0.9, 0.5, 0.3)
    moves: tuple[Action, ...] = ("up", "up", "right", "right", "right")
    for _ in range(4):
        state = (2, 0)
        for action in moves:
            target = game.move(state, action)
            agent.update(
                state, action, target, game.get_reward(state, action, target)
            )
            state = target
    examples: list[tuple[State, Action, float]] = [
        ((0, 0), "right", 0.25),
        ((0, 1), "right", 0.62),
        ((0, 2), "right", 0.94),
        ((1, 0), "up", 0.05),
    ]
    for position, action, value in examples:
        actual = agent.get_q_value(position, action)
        assert isclose(actual, value, abs_tol=0.005)
    assert agent.get_q_value((0, 1), "left") == 0


def test_bridge_answer() -> None:
    answer = question3()
    if answer == "NOT POSSIBLE":
        return
    assert isinstance(answer, tuple) and len(answer) == 2
    epsilon, learning_rate = answer
    assert 0 <= epsilon <= 1 and 0 <= learning_rate <= 1


def test_pacman_examples() -> None:
    if find_spec("tkinter") is None or find_spec("_tkinter") is None:
        pytest.skip("The Canvas Pacman module imports Tkinter.")

    root = Path(__file__).resolve().parents[1]
    local = root / "local_homeworks" / "homework7"
    starter = root / "homeworks" / "homework7"
    env = {**environ, "PYTHONPATH": pathsep.join((str(local), str(starter)))}
    script = Path(__file__).with_name("pacman_examples.py").resolve()
    result = subprocess.run(
        [sys.executable, "-B", str(script)],
        cwd=starter,
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    assert result.returncode == 0, result.stderr or result.stdout


def test_exploration_and_ties() -> None:
    greedy = QLearningAgent(ToyGame(), 0.5, 0.5, 0.0)
    explore = QLearningAgent(ToyGame(), 0.5, 0.5, 1.0)
    random_state = random.getstate()
    try:
        random.seed(5210)
        assert {greedy.get_best_policy("start") for _ in range(80)} == {
            "left",
            "right",
        }
        for agent in (greedy, explore):
            agent.update("start", "left", "terminal", 2.0)
        assert {greedy.get_action("start") for _ in range(20)} == {"left"}
        assert {explore.get_action("start") for _ in range(80)} == {
            "left",
            "right",
        }
    finally:
        random.setstate(random_state)


def shared_features(state: str, action: str) -> Mapping[Hashable, float]:
    if (state, action) == ("start", "left"):
        return {"shared": 2.0, "left": 1.0}
    if (state, action) == ("next", "exit"):
        return {"shared": 1.0, "exit": 3.0}
    return {}


def test_approximate_updates() -> None:
    agent = ApproximateQAgent(
        ToyGame(), 0.5, 0.5, 0.0, extractor=shared_features
    )
    assert agent.get_weight("shared") == 0
    agent.update("start", "left", "terminal", 2.0)
    assert isclose(agent.get_weight("shared"), 2.0)
    assert isclose(agent.get_weight("left"), 1.0)
    assert isclose(agent.get_q_value("start", "left"), 5.0)
    assert isclose(agent.get_q_value("next", "exit"), 2.0), "Shared feature"
    agent.update("next", "exit", "start", 1.0)
    assert isclose(agent.get_weight("shared"), 2.75)
    assert isclose(agent.get_weight("exit"), 2.25)
    assert isclose(agent.get_weight("left"), 1.0)
    assert agent.get_best_policy("start") == "left"
    assert agent.get_action("start") == "left"


def identity_features(state: str, action: str) -> Mapping[Hashable, float]:
    return {(state, action): 1.0}


def test_identity_matches_tabular() -> None:
    game = ToyGame()
    table = QLearningAgent(game, 0.5, 0.5, 0.0)
    approx = ApproximateQAgent(
        game, 0.5, 0.5, 0.0, extractor=identity_features
    )
    for state, action, next_state, reward in (
        ("next", "exit", "terminal", 8.0),
        ("start", "left", "next", 1.0),
        ("start", "right", "terminal", -2.0),
        ("start", "left", "next", 1.0),
    ):
        table.update(state, action, next_state, reward)
        approx.update(state, action, next_state, reward)
        for check_state in ("start", "next", "terminal"):
            assert isclose(
                table.get_value(check_state), approx.get_value(check_state)
            )
            for legal_action in game.get_actions(check_state):
                assert isclose(
                    table.get_q_value(check_state, legal_action),
                    approx.get_q_value(check_state, legal_action),
                )
