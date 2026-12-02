from pathlib import Path

from homeworks.homework5.homework5 import (
    Sudoku,
    read_board,
    sudoku_arcs,
    sudoku_cells,
)

DATA = Path(__file__).resolve().parents[1] / "homeworks" / "homework5"
DIGITS = set(range(1, 10))


def assert_solved(puzzle: Sudoku, filename: str) -> None:
    clues = (DATA / filename).read_text(encoding="utf-8").splitlines()
    grid = []
    for row, clue_row in enumerate(clues):
        solved_row = []
        for col, clue in enumerate(clue_row):
            values = puzzle.get_values((row, col))
            assert (
                len(values) == 1
            ), f"{filename}: cell {(row, col)} is {values}"
            (value,) = values
            assert clue == "*" or value == int(
                clue
            ), f"Changed clue {(row, col)}"
            solved_row.append(value)
        grid.append(solved_row)

    for index, column in enumerate(zip(*grid, strict=True)):
        assert set(grid[index]) == DIGITS, f"{filename}: invalid row {index}"
        assert set(column) == DIGITS, f"{filename}: invalid column {index}"
    for row in range(0, 9, 3):
        for col in range(0, 9, 3):
            block = {
                grid[r][c]
                for r in range(row, row + 3)
                for c in range(col, col + 3)
            }
            assert block == DIGITS, f"{filename}: invalid block {(row, col)}"


def test_read_puzzle() -> None:
    board = read_board(str(DATA / "medium1.txt"))
    assert len(board) == 81
    assert board[(0, 0)] == DIGITS
    assert board[(0, 1)] == {1}
    puzzle = Sudoku(board)
    assert puzzle.get_values((0, 0)) == DIGITS
    assert puzzle.get_values((0, 1)) == {1}


def test_cell_and_arc_topology() -> None:
    cells = sudoku_cells()
    arcs = sudoku_arcs()
    positions = {(r, c) for r in range(9) for c in range(9)}
    assert len(cells) == 81 and set(cells) == positions
    assert len(arcs) == 81 * 20 and len(set(arcs)) == len(arcs)
    for (row, col), (other_row, other_col) in arcs:
        assert (row, col) in positions and (other_row, other_col) in positions
        assert (row, col) != (other_row, other_col)
        same_block = (row // 3, col // 3) == (other_row // 3, other_col // 3)
        assert row == other_row or col == other_col or same_block


def test_prune_values() -> None:
    puzzle = Sudoku(read_board(str(DATA / "easy.txt")))
    cell = (0, 3)
    assert puzzle.remove_inconsistent_values(cell, (0, 0))
    assert puzzle.get_values(cell) == DIGITS - {8}
    assert puzzle.remove_inconsistent_values(cell, (0, 1))
    assert puzzle.get_values(cell) == DIGITS - {2, 8}
    assert not puzzle.remove_inconsistent_values(cell, (0, 4))
    assert puzzle.get_values(cell) == DIGITS - {2, 8}


def test_solve_easy() -> None:
    filename = "easy.txt"
    puzzle = Sudoku(read_board(str(DATA / filename)))
    puzzle.infer_ac3()
    assert_solved(puzzle, filename)


def test_solve_medium() -> None:
    for n in range(1, 5):
        filename = f"medium{n}.txt"
        puzzle = Sudoku(read_board(str(DATA / filename)))
        puzzle.infer_improved()
        assert_solved(puzzle, filename)


def test_solve_hard() -> None:
    for n in (1, 2):
        filename = f"hard{n}.txt"
        puzzle = Sudoku(read_board(str(DATA / filename)))
        puzzle.infer_with_guessing()
        assert_solved(puzzle, filename)
