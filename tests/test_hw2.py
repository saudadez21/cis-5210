import random

import pytest

from homeworks.homework2.homework2 import (
    LightsOutPuzzle,
    create_puzzle,
    n_queens_solutions,
    n_queens_valid,
    num_placements_all,
    num_placements_one_per_row,
    solve_distinct_disks,
    solve_identical_disks,
)


def _board_to_tuple(board: list[list[bool]]) -> tuple[tuple[bool, ...], ...]:
    return tuple(tuple(row) for row in board)


def _apply_moves_to_puzzle(
    p: LightsOutPuzzle, moves: list[tuple[int, int]]
) -> LightsOutPuzzle:
    q: LightsOutPuzzle = p.copy()
    for r, c in moves:
        q.perform_move(r, c)
    return q


def _simulate_identical(
    length: int, n: int, moves: list[tuple[int, int]]
) -> tuple[list[int], bool]:
    """Return (occupied_indices, moves_valid)."""
    # Represent as 1 for disk, 0 for empty
    cells = [1 if i < n else 0 for i in range(length)]
    valid = True
    for a, b in moves:
        if not (0 <= a < length and 0 <= b < length):
            valid = False
            break
        if cells[a] == 0:
            valid = False
            break
        dist = abs(b - a)
        if dist == 1:
            if cells[b] != 0:
                valid = False
                break
        elif dist == 2:
            mid = (a + b) // 2
            if cells[b] != 0 or cells[mid] == 0:
                valid = False
                break
        else:
            valid = False
            break
        # perform move
        cells[a], cells[b] = 0, 1
    occupied = [i for i, v in enumerate(cells) if v == 1]
    return occupied, valid


def _simulate_distinct(
    length: int, n: int, moves: list[tuple[int, int]]
) -> tuple[list[int | None], bool]:
    """
    Return (state, moves_valid); state holds disk ids (1..n) or None for empty.
    """
    cells: list[int | None] = [i + 1 if i < n else None for i in range(length)]
    valid = True
    for a, b in moves:
        if not (0 <= a < length and 0 <= b < length):
            valid = False
            break
        if cells[a] is None:
            valid = False
            break
        dist = abs(b - a)
        if dist == 1:
            if cells[b] is not None:
                valid = False
                break
        elif dist == 2:
            mid = (a + b) // 2
            if cells[b] is not None or cells[mid] is None:
                valid = False
                break
        else:
            valid = False
            break
        # perform move
        cells[a], cells[b] = None, cells[a]
    return cells, valid


# N-queens


@pytest.mark.parametrize(
    ("n", "expected"), [(1, 1), (2, 6), (3, 84), (4, 1820)]
)
def test_num_placements_all(n: int, expected: int) -> None:
    assert num_placements_all(n) == expected


@pytest.mark.parametrize(
    ("n", "expected"), [(1, 1), (2, 4), (3, 27), (4, 256)]
)
def test_num_placements_one_per_row(n: int, expected: int) -> None:
    assert num_placements_one_per_row(n) == expected


@pytest.mark.parametrize(
    ("board", "expected"),
    [([0, 0], False), ([0, 2], True), ([0, 1], False), ([0, 3, 1], True)],
)
def test_n_queens_valid(board: list[int], expected: bool) -> None:
    assert n_queens_valid(board) == expected


def test_six_queens_solutions() -> None:
    assert {tuple(board) for board in n_queens_solutions(6)} == {
        (1, 3, 5, 0, 2, 4),
        (2, 5, 1, 4, 0, 3),
        (3, 0, 4, 1, 5, 2),
        (4, 2, 0, 5, 3, 1),
    }


def test_eight_queens_solution_count() -> None:
    assert len(n_queens_solutions(8)) == 92


# Lights Out


@pytest.mark.parametrize(
    "board",
    [
        [[True, False], [False, True]],
        [[True, True], [True, True]],
    ],
    ids=["mixed", "all-on"],
)
def test_get_board(board: list[list[bool]]) -> None:
    assert LightsOutPuzzle(board).get_board() == board


@pytest.mark.parametrize(("rows", "cols"), [(2, 2), (2, 3)])
def test_create_puzzle(rows: int, cols: int) -> None:
    assert create_puzzle(rows, cols).get_board() == [[False] * cols] * rows


@pytest.mark.parametrize(
    ("row", "col", "expected"),
    [
        (
            1,
            1,
            [[False, True, False], [True, True, True], [False, True, False]],
        ),
        (
            0,
            0,
            [[True, True, False], [True, False, False], [False, False, False]],
        ),
    ],
    ids=["center", "top-left"],
)
def test_perform_move(row: int, col: int, expected: list[list[bool]]) -> None:
    puzzle = create_puzzle(3, 3)
    puzzle.perform_move(row, col)
    assert puzzle.get_board() == expected


def test_scramble_varies_the_board_and_preserves_solvability() -> None:
    state = random.getstate()
    try:
        random.seed(521)
        outcomes = set()
        for _ in range(64):
            single = create_puzzle(1, 1)
            single.scramble()
            outcomes.add(single.get_board()[0][0])
        assert outcomes == {False, True}, "A lone light can flip or stay off."

        puzzle = create_puzzle(3, 3)
        puzzle.scramble()
        moves = puzzle.find_solution()
        assert moves is not None
        assert _apply_moves_to_puzzle(puzzle, moves).is_solved()
    finally:
        random.setstate(state)


@pytest.mark.parametrize(
    ("board", "solved"),
    [
        ([[True, False], [False, True]], False),
        ([[False, False], [False, False]], True),
    ],
    ids=["lights-on", "all-off"],
)
def test_is_solved(board: list[list[bool]], solved: bool) -> None:
    assert LightsOutPuzzle(board).is_solved() is solved


def test_copy_is_independent() -> None:
    puzzle = create_puzzle(3, 3)
    copied = puzzle.copy()
    assert puzzle.get_board() == copied.get_board()
    puzzle.perform_move(1, 1)
    assert puzzle.get_board() != copied.get_board()


def test_successor_boards() -> None:
    puzzle = create_puzzle(2, 2)
    actual = {
        ((row, col), _board_to_tuple(child.get_board()))
        for (row, col), child in puzzle.successors()
    }
    assert actual == {
        ((0, 0), ((True, True), (True, False))),
        ((0, 1), ((True, True), (False, True))),
        ((1, 0), ((True, False), (True, True))),
        ((1, 1), ((False, True), (True, True))),
    }


@pytest.mark.parametrize(
    ("rows", "count"), [(2, 6), (3, 12), (4, 20), (5, 30)]
)
def test_successor_count(rows: int, count: int) -> None:
    puzzle = create_puzzle(rows, rows + 1)
    assert len(list(puzzle.successors())) == count


def test_find_shortest_solution() -> None:
    puzzle = create_puzzle(2, 3)
    for row in range(2):
        for col in range(3):
            puzzle.perform_move(row, col)
    moves = puzzle.find_solution()
    assert moves is not None
    assert _apply_moves_to_puzzle(puzzle, moves).is_solved()
    assert len(moves) == 2


def test_find_solution_for_unsolvable_board() -> None:
    puzzle = LightsOutPuzzle([[True, False, False], [False, False, False]])
    assert puzzle.find_solution() is None


# Linear disk movement


@pytest.mark.parametrize(
    ("length", "n", "optimal_length", "expected_occupied"),
    [
        (4, 2, 2, [2, 3]),
        (5, 2, 3, [3, 4]),
        (4, 3, 2, [1, 2, 3]),
        (5, 3, 4, [2, 3, 4]),
    ],
)
def test_solve_identical_disks(
    length: int, n: int, optimal_length: int, expected_occupied: list[int]
) -> None:
    moves = solve_identical_disks(length, n)
    assert moves is not None
    occupied, valid = _simulate_identical(length, n, moves)
    assert valid, moves
    assert occupied == expected_occupied
    assert len(moves) == optimal_length


@pytest.mark.parametrize(
    ("length", "n", "optimal_length"),
    [(4, 2, 3), (5, 2, 3), (4, 3, 6), (5, 3, 5)],
)
def test_solve_distinct_disks(
    length: int, n: int, optimal_length: int
) -> None:
    moves = solve_distinct_disks(length, n)
    assert moves is not None
    state, valid = _simulate_distinct(length, n, moves)
    assert valid, moves
    assert state == [None] * (length - n) + list(range(n, 0, -1))
    assert len(moves) == optimal_length
