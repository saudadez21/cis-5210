"""Starter interfaces for the Markov decision processes assignment."""

from typing import Literal, Protocol

class MDPGame[State, Action](Protocol):
    states: set[State]

    def get_actions(self, state: State) -> set[Action]: ...

    def get_transitions(
        self, current_state: State, action: Action
    ) -> dict[State, float]: ...

    def get_reward(
        self, current_state: State, action: Action, next_state: State
    ) -> float: ...


class ValueIterationAgent[State, Action]:
    def __init__(self, game: MDPGame[State, Action], discount: float) -> None:
        ...

    def get_value(self, state: State) -> float:
        ...

    def get_q_value(self, state: State, action: Action) -> float:
        ...

    def get_best_policy(self, state: State) -> Action | None:
        ...

    def iterate(self) -> None:
        ...


class PolicyIterationAgent[State, Action](ValueIterationAgent[State, Action]):
    def iterate(self) -> None:
        ...


type PolicyParameters = tuple[float, float, float] | Literal["NOT POSSIBLE"]


def question_3() -> tuple[float, float]:
    ...


def question_4a() -> PolicyParameters:
    ...


def question_4b() -> PolicyParameters:
    ...


def question_4c() -> PolicyParameters:
    ...


def question_4d() -> PolicyParameters:
    ...


def question_4e() -> PolicyParameters:
    ...
