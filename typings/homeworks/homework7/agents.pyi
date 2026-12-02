"""Starter interfaces for the reinforcement learning assignment."""

from collections.abc import Callable, Hashable, Mapping
from typing import Literal, Protocol

class ActionProvider[State, Action](Protocol):
    def get_actions(self, state: State) -> set[Action]: ...


class QLearningAgent[State, Action]:
    def __init__(
        self,
        game: ActionProvider[State, Action],
        discount: float,
        learning_rate: float,
        explore_prob: float,
    ) -> None:
        ...

    def get_q_value(self, state: State, action: Action) -> float:
        ...

    def get_value(self, state: State) -> float:
        ...

    def get_best_policy(self, state: State) -> Action | None:
        ...

    def update(
        self, state: State, action: Action, next_state: State, reward: float
    ) -> None:
        ...

    def get_action(self, state: State) -> Action | None:
        ...


class ApproximateQAgent[State, Action](QLearningAgent[State, Action]):
    def __init__(
        self,
        game: ActionProvider[State, Action],
        discount: float,
        learning_rate: float,
        explore_prob: float,
        *,
        extractor: Callable[[State, Action], Mapping[Hashable, float]],
    ) -> None:
        ...

    def get_weight(self, feature: Hashable) -> float:
        ...

    def get_q_value(self, state: State, action: Action) -> float:
        ...

    def update(
        self, state: State, action: Action, next_state: State, reward: float
    ) -> None:
        ...


def question3() -> tuple[float, float] | Literal["NOT POSSIBLE"]:
    ...
