"""Starter interfaces for the dominoes assignment."""

from __future__ import annotations

from collections.abc import Iterator

type Board = list[list[bool]]
type Move = tuple[int, int]


def create_dominoes_game(rows: int, cols: int) -> DominoesGame:
    ...


class DominoesGame:
    def __init__(self, board: Board) -> None:
        ...

    def get_board(self) -> Board:
        ...

    def reset(self) -> None:
        ...

    def is_legal_move(self, row: int, col: int, vertical: bool) -> bool:
        ...

    def legal_moves(self, vertical: bool) -> Iterator[Move]:
        ...

    def perform_move(self, row: int, col: int, vertical: bool) -> None:
        ...

    def game_over(self, vertical: bool) -> bool:
        ...

    def copy(self) -> DominoesGame:
        ...

    def successors(
        self, vertical: bool
    ) -> Iterator[tuple[Move, DominoesGame]]:
        ...

    def get_random_move(self, vertical: bool) -> Move | None:
        ...

    def get_best_move(
        self, vertical: bool, limit: int
    ) -> tuple[Move | None, int, int]:
        ...
