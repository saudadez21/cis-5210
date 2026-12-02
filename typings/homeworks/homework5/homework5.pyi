"""Starter interfaces for the Sudoku assignment."""

from os import PathLike

type Cell = tuple[int, int]
type Board = dict[Cell, set[int]]


def sudoku_cells() -> list[Cell]:
    ...


def sudoku_arcs() -> list[tuple[Cell, Cell]]:
    ...


def read_board(path: str | PathLike[str]) -> Board:
    ...


class Sudoku:
    CELLS: list[Cell]
    ARCS: list[tuple[Cell, Cell]]

    def __init__(self, board: Board) -> None:
        ...

    def get_values(self, cell: Cell) -> set[int]:
        ...

    def remove_inconsistent_values(self, cell1: Cell, cell2: Cell) -> bool:
        ...

    def infer_ac3(self) -> bool | None:
        ...

    def infer_improved(self) -> bool | None:
        ...

    def infer_with_guessing(self) -> bool | None:
        ...
