from __future__ import annotations

from math import isclose

from homeworks.homework6.agents import (
    PolicyIterationAgent,
    ValueIterationAgent,
    question_3,
    question_4a,
    question_4b,
    question_4c,
    question_4d,
    question_4e,
)

from .gridworld_fixtures import (
    BOOK,
    BRIDGE,
    DISCOUNT,
    Action,
    Gridworld,
    State,
)


class ToyMDP:
    """A probabilistic fork, a discounted cycle, and a loss-only state."""

    transitions = {
        "start": {"safe": {"end": 1.0}, "risky": {"exit": 0.75, "end": 0.25}},
        "exit": {"leave": {"end": 1.0}},
        "loop_a": {"wait": {"loop_b": 1.0}},
        "loop_b": {"wait": {"loop_a": 1.0}},
        "loss": {"lose": {"end": 1.0}},
    }
    rewards = {
        ("start", "safe", "end"): 1.0,
        ("start", "risky", "end"): -1.0,
        ("exit", "leave", "end"): 4.0,
        ("loop_a", "wait", "loop_b"): 1.0,
        ("loop_b", "wait", "loop_a"): 1.0,
        ("loss", "lose", "end"): -3.0,
    }
    states = set(transitions)

    def get_actions(self, state: str) -> set[str]:
        return set(self.transitions.get(state, {}))

    def get_transitions(
        self, current_state: str, action: str
    ) -> dict[str, float]:
        return self.transitions[current_state][action]

    def get_reward(
        self, current_state: str, action: str, next_state: str
    ) -> float:
        return self.rewards.get((current_state, action, next_state), 0.0)


def test_initial_values() -> None:
    game = ToyMDP()
    agent = ValueIterationAgent(game, 0.5)
    assert all(agent.get_value(state) == 0 for state in game.states)
    assert agent.get_value("end") == 0
    assert agent.get_best_policy("end") is None
    assert isclose(agent.get_q_value("start", "risky"), -0.25)
    assert agent.get_best_policy("start") == "safe"


def test_synchronous_value_iteration() -> None:
    agent = ValueIterationAgent(ToyMDP(), 0.5)
    agent.iterate()
    expected = {
        "start": 1.0,
        "exit": 4.0,
        "loop_a": 1.0,
        "loop_b": 1.0,
        "loss": -3.0,
    }
    for state, value in expected.items():
        assert isclose(agent.get_value(state), value), state
    assert isclose(agent.get_q_value("start", "risky"), 1.25)
    assert agent.get_best_policy("start") == "risky"
    assert agent.get_best_policy("loss") == "lose"
    agent.iterate()
    assert isclose(agent.get_value("start"), 1.25)
    assert isclose(agent.get_value("loop_a"), 1.5)
    assert isclose(agent.get_value("loop_b"), 1.5)


def test_fixed_policy_evaluation() -> None:
    agent = PolicyIterationAgent(ToyMDP(), 0.5)
    agent.iterate()
    assert isclose(agent.get_value("start"), 1.0)
    assert isclose(agent.get_value("loop_a"), 2.0, abs_tol=2e-6)
    assert isclose(agent.get_value("loop_b"), 2.0, abs_tol=2e-6)
    assert agent.get_best_policy("start") == "risky"
    agent.iterate()
    assert isclose(agent.get_value("start"), 1.25)


def test_converged_agents_agree() -> None:
    game = ToyMDP()
    value = ValueIterationAgent(game, 0.5)
    policy = PolicyIterationAgent(game, 0.5)
    for _ in range(25):
        value.iterate()
    for _ in range(3):
        policy.iterate()
    for state in game.states | {"end"}:
        assert isclose(
            value.get_value(state), policy.get_value(state), abs_tol=2e-6
        ), state
        assert value.get_best_policy(state) == policy.get_best_policy(
            state
        ), state


def solve_grid(
    game: Gridworld, discount: float
) -> ValueIterationAgent[State, Action]:
    agent = ValueIterationAgent(game, discount)
    for _ in range(100):
        agent.iterate()
    return agent


def follow_policy(
    agent: ValueIterationAgent[State, Action], game: Gridworld, start: State
) -> list[State]:
    path = [start]
    while path[-1] in game.states:
        action = agent.get_best_policy(path[-1])
        assert action in game.get_actions(path[-1])
        assert action is not None
        step = game.move(path[-1], action)
        if step in path:
            break
        path.append(step)
    return path


def test_book_grid_example() -> None:
    grid = Gridworld(BOOK, noise=0.2)
    agent = ValueIterationAgent(grid, 0.9)
    for _ in range(5):
        agent.iterate()
    values = {
        (0, 0): 0.65,
        (0, 1): 0.82,
        (0, 2): 0.94,
        (1, 0): 0.46,
        (1, 2): 0.63,
        (2, 0): 0.24,
        (2, 1): 0.34,
        (2, 2): 0.48,
        (2, 3): 0.21,
    }
    for state, value in values.items():
        assert isclose(agent.get_value(state), value, abs_tol=0.005), state


def test_bridge_example() -> None:
    start = (1, 1)
    grid = Gridworld(BRIDGE, noise=0.2)
    default = solve_grid(grid, 0.9)
    values = (-19.20, -33.82, -40.62, -28.64, -12.00)
    for col, expected in enumerate(values, 1):
        assert isclose(default.get_value((1, col)), expected, abs_tol=0.005)
    assert follow_policy(default, grid, start)[-1] == (1, 0)

    discount, noise = question_3()
    assert 0 <= discount <= 1 and 0 <= noise <= 1
    assert isclose(discount, 0.9) != isclose(noise, 0.2)
    adjusted = Gridworld(BRIDGE, noise)
    agent = solve_grid(adjusted, discount)
    assert follow_policy(agent, adjusted, start)[-1] == (1, 6)


def test_discount_policies() -> None:
    for answer, exit_cell, risk in (
        (question_4a, (2, 2), True),
        (question_4b, (2, 2), False),
        (question_4c, (2, 4), True),
        (question_4d, (2, 4), False),
        (question_4e, None, None),
    ):
        parameters = answer()
        assert isinstance(parameters, tuple), (answer.__name__, parameters)
        discount, noise, reward = parameters
        assert 0 <= discount <= 1 and 0 <= noise <= 1
        game = Gridworld(DISCOUNT, noise, reward)
        path = follow_policy(solve_grid(game, discount), game, (3, 0))
        terminal = None if path[-1] in game.states else path[-1]
        assert terminal == exit_cell, (answer.__name__, path)
        if risk is not None:
            near_cliff = any(row == 3 and col > 0 for row, col in path)
            assert near_cliff == risk, (answer.__name__, path)
