"""The handout's grids without the Tkinter interface."""

from collections import defaultdict
from typing import Literal

type State = tuple[int, int]
type Action = Literal["up", "down", "left", "right"]
type Grid = tuple[tuple[str | float, ...], ...]

BOOK: Grid = (
    (" ", " ", " ", 1.0),
    (" ", "#", " ", -1.0),
    (" ", " ", " ", " "),
)
BRIDGE: Grid = (
    ("#", -100.0, -100.0, -100.0, -100.0, -100.0, "#"),
    (1.0, " ", " ", " ", " ", " ", 10.0),
    ("#", -100.0, -100.0, -100.0, -100.0, -100.0, "#"),
)
DISCOUNT: Grid = (
    (" ", " ", " ", " ", " "),
    (" ", "#", " ", " ", " "),
    (" ", "#", 1.0, "#", 10.0),
    (" ", " ", " ", " ", " "),
    (-10.0, -10.0, -10.0, -10.0, -10.0),
)
STEPS: dict[Action, State] = {
    "up": (-1, 0),
    "down": (1, 0),
    "left": (0, -1),
    "right": (0, 1),
}


class Gridworld:
    def __init__(
        self, cells: Grid, noise: float = 0.0, living_reward: float = 0.0
    ) -> None:
        self.cells = cells
        self.noise = noise
        self.living_reward = living_reward
        self.states = {
            (row, col)
            for row, items in enumerate(cells)
            for col, cell in enumerate(items)
            if cell == " "
        }

    def get_actions(self, state: State) -> set[Action]:
        return set(STEPS) if state in self.states else set()

    def move(self, state: State, action: Action) -> State:
        row, col = state
        dr, dc = STEPS[action]
        r, c = row + dr, col + dc
        if (
            0 <= r < len(self.cells)
            and 0 <= c < len(self.cells[r])
            and self.cells[r][c] != "#"
        ):
            return r, c
        return state

    def get_transitions(
        self, current_state: State, action: Action
    ) -> dict[State, float]:
        outcomes: dict[State, float] = defaultdict(float)
        outcomes[self.move(current_state, action)] += 1 - self.noise
        if self.noise:
            dr, _ = STEPS[action]
            sideways: tuple[Action, Action] = (
                ("left", "right") if dr else ("up", "down")
            )
            for direction in sideways:
                outcomes[self.move(current_state, direction)] += self.noise / 2
        return dict(outcomes)

    def get_reward(
        self, current_state: State, action: Action, next_state: State
    ) -> float:
        row, col = next_state
        cell = self.cells[row][col]
        return cell if isinstance(cell, float) else self.living_reward
