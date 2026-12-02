"""Check the handout's Pacman configurations without opening a window."""

import random

from agents import ApproximateQAgent, QLearningAgent
from pacman import (
    PRESET_LAYOUTS,
    Pacman,
    State,
    convert_walls,
    identity_extractor,
    simple_extractor,
)


def check_examples() -> None:
    random.seed(5210)
    for layout, features in (
        ("small", None),
        ("medium", None),
        ("small", identity_extractor),
        ("small", simple_extractor),
        ("medium", simple_extractor),
    ):
        grid = PRESET_LAYOUTS[layout]
        initial = State(
            **grid, conv_walls=convert_walls(grid["size"], grid["walls"])
        )
        if features is None:
            agent = QLearningAgent(Pacman, 0.8, 0.2, 0.05)
        else:
            agent = ApproximateQAgent(
                Pacman, 0.8, 0.2, 0.05, extractor=features
            )

        state = initial
        for learning in (True, False):
            # Exercise the training and evaluation paths. Win rates depend
            # on exploration and ghost movement, so they are not a fixture.
            for _ in range(100):
                if state._won or state._lost:
                    state = initial
                if learning:
                    action = agent.get_action(state)
                else:
                    action = agent.get_best_policy(state)
                assert action in Pacman.get_actions(state), (layout, action)
                next_state = state._move(action)
                if learning:
                    reward = (
                        len(next_state._dots) - len(state._dots)
                    ) * 10 - 1
                    if next_state._won:
                        reward += 500
                    elif next_state._lost:
                        reward -= 500
                    agent.update(state, action, next_state, reward)
                state = next_state


if __name__ == "__main__":
    check_examples()
