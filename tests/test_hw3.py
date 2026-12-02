from collections import deque
from collections.abc import Sequence
from math import isclose, sqrt
from typing import Literal

import pytest

from homeworks.homework3.homework3 import (
    TilePuzzle,
    create_tile_puzzle,
    find_path,
    solve_distinct_disks,
)

Direction = Literal["up", "down", "left", "right"]
Point = tuple[int, int]
Board = list[list[int]]
Scene = list[list[bool]]
State = tuple[int, ...]  # 0 means empty, else disk id 1..n
Move = tuple[int, int]  # (from, to)


def deepcopy_board(b: Board) -> Board:
    return [row[:] for row in b]


def flatten(b: Board) -> list[int]:
    return [x for row in b for x in row]


def is_valid_board(b: Board) -> bool:
    if not b or not b[0]:
        return False
    r, c = len(b), len(b[0])
    flat = flatten(b)
    return sorted(flat) == list(range(r * c))


def apply_tile_moves_and_check(
    start_board: Board, moves: Sequence[Direction]
) -> bool:
    """Returns True if applying moves reaches solved state."""
    p = TilePuzzle(deepcopy_board(start_board))
    for m in moves:
        if not p.perform_move(m):
            return False
    return p.is_solved()


def path_is_valid(
    path: Sequence[Point] | None,
    start: Point,
    goal: Point,
    scene: Scene,
) -> bool:
    if path is None or not path:
        return False
    if path[0] != start or path[-1] != goal:
        return False
    rows, cols = len(scene), len(scene[0])

    def in_bounds(r: int, c: int) -> bool:
        return 0 <= r < rows and 0 <= c < cols

    last = path[0]
    if scene[last[0]][last[1]]:  # start on obstacle
        return False
    for cur in path[1:]:
        if not in_bounds(cur[0], cur[1]):
            return False
        if scene[cur[0]][cur[1]]:
            return False
        dr = abs(cur[0] - last[0])
        dc = abs(cur[1] - last[1])
        if dr > 1 or dc > 1 or (dr == 0 and dc == 0):
            return False
        last = cur
    return True


def path_cost(path: Sequence[Point]) -> float:
    """Euclidean cost over 8-connected steps."""
    total = 0.0
    for a, b in zip(path, path[1:], strict=False):
        dr = abs(a[0] - b[0])
        dc = abs(a[1] - b[1])
        total += sqrt(dr * dr + dc * dc)
    return total


def initial_distinct_state(length: int, n: int) -> State:
    return tuple(list(range(1, n + 1)) + [0] * (length - n))


def goal_distinct_state(length: int, n: int) -> State:
    # end of row, reversed order: left->right = n, n-1, ..., 1
    return tuple([0] * (length - n) + list(range(n, 0, -1)))


def apply_disk_move(state: State, mv: Move) -> State | None:
    i, j = mv
    if i < 0 or i >= len(state) or j < 0 or j >= len(state):
        return None
    if state[i] == 0 or state[j] != 0:
        return None
    d = abs(j - i)
    if d == 1:
        pass  # adjacent
    elif d == 2:
        mid = (i + j) // 2
        if state[mid] == 0:
            return None
    else:
        return None
    s = list(state)
    s[j], s[i] = s[i], 0
    return tuple(s)


def bfs_opt_length_distinct(length: int, n: int) -> int:
    start = initial_distinct_state(length, n)
    goal = goal_distinct_state(length, n)
    if start == goal:
        return 0
    q = deque([start])
    dist = {start: 0}
    while q:
        s = q.popleft()
        d = dist[s]
        # generate legal moves
        for i, disk in enumerate(s):
            if disk == 0:
                continue
            # try i-1, i+1 (adjacent), i-2, i+2 (jump)
            for j in (i - 1, i + 1, i - 2, i + 2):
                ns = apply_disk_move(s, (i, j))
                if ns is None or ns in dist:
                    continue
                dist[ns] = d + 1
                if ns == goal:
                    return d + 1
                q.append(ns)
    return -1


def check_disks_solution(
    length: int,
    n: int,
    moves: Sequence[Move] | None,
) -> tuple[bool, int, int]:
    optimal = bfs_opt_length_distinct(length, n)
    if moves is None:
        return (False, -1, optimal)
    s = initial_distinct_state(length, n)
    for mv in moves:
        ns = apply_disk_move(s, mv)
        if ns is None:
            return (False, len(moves), optimal)
        s = ns
    reached = s == goal_distinct_state(length, n)
    return (reached, len(moves), optimal)


# Tile puzzle


@pytest.mark.parametrize("board", [[[1, 2], [3, 0]], [[0, 1], [3, 2]]])
def test_get_board(board: Board) -> None:
    assert TilePuzzle(board).get_board() == board


@pytest.mark.parametrize(
    ("rows", "cols", "expected"),
    [
        (3, 3, [[1, 2, 3], [4, 5, 6], [7, 8, 0]]),
        (2, 4, [[1, 2, 3, 4], [5, 6, 7, 0]]),
    ],
)
def test_create_tile_puzzle(rows: int, cols: int, expected: Board) -> None:
    board = create_tile_puzzle(rows, cols).get_board()
    assert board == expected
    assert is_valid_board(board)


def test_perform_legal_move() -> None:
    puzzle = create_tile_puzzle(3, 3)
    assert puzzle.perform_move("up")
    assert puzzle.get_board() == [[1, 2, 3], [4, 5, 0], [7, 8, 6]]


def test_perform_out_of_bounds_move() -> None:
    puzzle = create_tile_puzzle(3, 3)
    assert not puzzle.perform_move("down")
    assert puzzle.get_board() == [[1, 2, 3], [4, 5, 6], [7, 8, 0]]


def test_perform_invalid_direction() -> None:
    puzzle = create_tile_puzzle(2, 2)
    assert not puzzle.perform_move("invalid")  # type: ignore[arg-type]


def test_scramble_zero_moves() -> None:
    puzzle = create_tile_puzzle(3, 3)
    before = deepcopy_board(puzzle.get_board())
    puzzle.scramble(0)
    after = puzzle.get_board()
    assert after == before
    assert is_valid_board(after)


def test_scramble_one_legal_move() -> None:
    puzzle = TilePuzzle([[1, 2, 3], [4, 0, 5], [6, 7, 8]])
    puzzle.scramble(1)
    assert puzzle.get_board() in [
        [[1, 0, 3], [4, 2, 5], [6, 7, 8]],
        [[1, 2, 3], [4, 7, 5], [6, 0, 8]],
        [[1, 2, 3], [0, 4, 5], [6, 7, 8]],
        [[1, 2, 3], [4, 5, 0], [6, 7, 8]],
    ]


def test_is_solved() -> None:
    assert TilePuzzle([[1, 2], [3, 0]]).is_solved()
    assert not TilePuzzle([[0, 1], [3, 2]]).is_solved()


def test_copy_is_independent() -> None:
    puzzle = create_tile_puzzle(3, 3)
    copied = puzzle.copy()
    assert puzzle.get_board() == copied.get_board()
    puzzle.perform_move("left")
    assert puzzle.get_board() != copied.get_board()


def test_successors_from_corner() -> None:
    puzzle = create_tile_puzzle(3, 3)
    successors = list(puzzle.successors())
    expected = {
        "up": [[1, 2, 3], [4, 5, 0], [7, 8, 6]],
        "left": [[1, 2, 3], [4, 5, 6], [7, 0, 8]],
    }
    assert {direction for direction, _ in successors} == expected.keys()
    for direction, child in successors:
        assert child.get_board() == expected[direction]


def test_successors_from_center() -> None:
    puzzle = TilePuzzle([[1, 2, 3], [4, 0, 5], [6, 7, 8]])
    successors = list(puzzle.successors())
    expected = {
        "up": [[1, 0, 3], [4, 2, 5], [6, 7, 8]],
        "down": [[1, 2, 3], [4, 7, 5], [6, 0, 8]],
        "left": [[1, 2, 3], [0, 4, 5], [6, 7, 8]],
        "right": [[1, 2, 3], [4, 5, 0], [6, 7, 8]],
    }
    assert len(successors) == len(expected)
    assert {
        direction: child.get_board() for direction, child in successors
    } == expected


def test_iddfs_solutions_are_legal_and_optimal() -> None:
    board = [[4, 1, 2], [0, 5, 3], [7, 8, 6]]
    solutions = list(TilePuzzle(board).find_solutions_iddfs())
    assert {len(moves) for moves in solutions} == {5}
    for moves in solutions:
        assert apply_tile_moves_and_check(board, moves), moves


def test_iddfs_yields_both_optimal_solutions() -> None:
    puzzle = TilePuzzle([[1, 2, 3], [4, 0, 8], [7, 6, 5]])
    assert {tuple(moves) for moves in puzzle.find_solutions_iddfs()} == {
        ("down", "right", "up", "left", "down", "right"),
        ("right", "down", "left", "up", "right", "down"),
    }


@pytest.mark.parametrize(
    ("board", "optimal_length"),
    [
        ([[4, 1, 2], [0, 5, 3], [7, 8, 6]], 5),
        ([[1, 2, 3], [4, 0, 5], [6, 7, 8]], 14),
    ],
    ids=["handout", "center"],
)
def test_a_star_returns_a_shortest_solution(
    board: Board, optimal_length: int
) -> None:
    moves = TilePuzzle(deepcopy_board(board)).find_solution_a_star()
    assert apply_tile_moves_and_check(board, moves), moves
    assert len(moves) == optimal_length


# Grid navigation


@pytest.mark.parametrize(
    ("start", "goal", "scene", "optimal_cost"),
    [
        (
            (0, 0),
            (2, 1),
            [
                [False, False, False],
                [False, True, False],
                [False, False, False],
            ],
            1 + sqrt(2),
        ),
        ((1, 0), (1, 2), [[False, False, False], [False, False, False]], 2.0),
    ],
    ids=["diagonal-around-obstacle", "straight-line"],
)
def test_find_path_is_legal_and_shortest(
    start: Point, goal: Point, scene: Scene, optimal_cost: float
) -> None:
    path = find_path(start, goal, scene)
    assert path is not None
    assert path_is_valid(path, start, goal, scene), path
    assert isclose(path_cost(path), optimal_cost)


@pytest.mark.parametrize(
    ("start", "goal", "scene"),
    [
        (
            (0, 0),
            (0, 2),
            [[False, True, False], [False, True, False], [False, True, False]],
        ),
        ((0, 0), (1, 1), [[True, False], [False, False]]),
        ((1, 1), (0, 0), [[True, False], [False, False]]),
    ],
    ids=["wall-between-points", "blocked-start", "blocked-goal"],
)
def test_find_path_returns_none(
    start: Point, goal: Point, scene: Scene
) -> None:
    assert find_path(start, goal, scene) is None


def test_find_path_start_is_goal() -> None:
    scene = [[False, False], [False, False]]
    assert find_path((1, 1), (1, 1), scene) == [(1, 1)]


# Linear distinct disks (A*)


@pytest.mark.parametrize(("length", "n"), [(3, 1), (4, 2), (5, 2), (5, 3)])
def test_solve_distinct_disks_is_legal_and_optimal(
    length: int, n: int
) -> None:
    moves = solve_distinct_disks(length, n)
    valid, actual_length, optimal_length = check_disks_solution(
        length, n, moves
    )
    assert valid, moves
    assert actual_length == optimal_length
