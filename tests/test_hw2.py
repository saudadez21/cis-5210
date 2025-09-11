#!/usr/bin/env python3

# ruff: noqa: I001
# fmt: off
from homeworks.homework2 import (
    # Section 1
    num_placements_all,
    num_placements_one_per_row,
    n_queens_valid,
    n_queens_solutions,
    # Section 2
    LightsOutPuzzle,
    create_puzzle,
    # Section 3
    solve_identical_disks,
    solve_distinct_disks,
)
# fmt: on
from collections.abc import Callable, Iterable
from typing import Any

from .register import register_testcase
from .ui import print_error, print_fail, print_pass

import random

HOMEWORK_KEY = "hw2"


# ---------- helpers ----------


def run_cases(
    func: Callable[[Any], Any],
    cases: Iterable[tuple[Any, Any, Any]],
) -> bool:
    """
    Run equality cases.
    """
    ok = True
    for name, arg, expected in cases:
        try:
            got = func(arg)
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok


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
    """Return (state, moves_valid); state holds disk ids (1..n) or None for empty."""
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


# ----------------------------
# Section 1 - N-Queens
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="1.1.a",
    test_name="num_placements_all",
)
def question_1_1_a() -> bool:
    cases: list[tuple[str, Any, Any]] = [
        ("n=1", 1, 1),
        ("n=2", 2, 6),
        ("n=3", 3, 84),
        ("n=4", 4, 1820),
    ]
    return run_cases(num_placements_all, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="1.1.b",
    test_name="num_placements_one_per_row",
)
def question_1_1_b() -> bool:
    cases: list[tuple[str, Any, Any]] = [
        ("n=1", 1, 1),
        ("n=2", 2, 4),
        ("n=3", 3, 27),
        ("n=4", 4, 256),
    ]
    return run_cases(num_placements_one_per_row, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="1.2",
    test_name="n_queens_valid",
)
def question_1_2() -> bool:
    cases: list[tuple[str, Any, Any]] = [
        ("example 1", [0, 0], False),
        ("example 2", [0, 2], True),
        ("example 3", [0, 1], False),
        ("example 4", [0, 3, 1], True),
    ]
    return run_cases(n_queens_valid, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="1.3",
    test_name="n_queens_solutions",
)
def question_1_3() -> bool:
    ok = True
    expected6 = {
        (1, 3, 5, 0, 2, 4),
        (2, 5, 1, 4, 0, 3),
        (3, 0, 4, 1, 5, 2),
        (4, 2, 0, 5, 3, 1),
    }
    try:
        sols6 = n_queens_solutions(6)
        got6 = {tuple(s) for s in sols6}
        if got6 == expected6:
            print_pass("n=6 exact solutions")
        else:
            ok = False
            print_fail("n=6 exact solutions", expected6, got6)
    except Exception as e:
        ok = False
        print_error("n=6 exact solutions", e)

    try:
        count8 = len(n_queens_solutions(8))
        if count8 == 92:
            print_pass("n=8 count")
        else:
            ok = False
            print_fail("n=8 count", 92, count8)
    except Exception as e:
        ok = False
        print_error("n=8 count", e)

    return ok


# ----------------------------
# Section 2 - Lights Out
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.1",
    test_name="LightsOut __init__ and get_board",
)
def question_2_1() -> bool:
    ok = True
    try:
        b = [[True, False], [False, True]]
        p = LightsOutPuzzle(b)
        if p.get_board() == b:
            print_pass("init/get_board example 1")
        else:
            ok = False
            print_fail("init/get_board example 1", b, p.get_board())
    except Exception as e:
        ok = False
        print_error("init/get_board example 1", e)

    try:
        b = [[True, True], [True, True]]
        p = LightsOutPuzzle(b)
        if p.get_board() == b:
            print_pass("init/get_board example 2")
        else:
            ok = False
            print_fail("init/get_board example 2", b, p.get_board())
    except Exception as e:
        ok = False
        print_error("init/get_board example 2", e)

    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.2",
    test_name="create_puzzle",
)
def question_2_2() -> bool:
    ok = True
    try:
        p = create_puzzle(2, 2)
        expected = [[False, False], [False, False]]
        if p.get_board() == expected:
            print_pass("2x2 all off")
        else:
            ok = False
            print_fail("2x2 all off", expected, p.get_board())
    except Exception as e:
        ok = False
        print_error("2x2 all off", e)

    try:
        p = create_puzzle(2, 3)
        expected = [[False, False, False], [False, False, False]]
        if p.get_board() == expected:
            print_pass("2x3 all off")
        else:
            ok = False
            print_fail("2x3 all off", expected, p.get_board())
    except Exception as e:
        ok = False
        print_error("2x3 all off", e)

    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.3",
    test_name="perform_move",
)
def question_2_3() -> bool:
    ok = True
    try:
        p = create_puzzle(3, 3)
        p.perform_move(1, 1)
        expected = [
            [False, True, False],
            [True, True, True],
            [False, True, False],
        ]
        if p.get_board() == expected:
            print_pass("perform_move center on 3x3")
        else:
            ok = False
            print_fail("perform_move center on 3x3", expected, p.get_board())
    except Exception as e:
        ok = False
        print_error("perform_move center on 3x3", e)

    try:
        p = create_puzzle(3, 3)
        p.perform_move(0, 0)
        expected = [
            [True, True, False],
            [True, False, False],
            [False, False, False],
        ]
        if p.get_board() == expected:
            print_pass("perform_move top-left on 3x3")
        else:
            ok = False
            print_fail("perform_move top-left on 3x3", expected, p.get_board())
    except Exception as e:
        ok = False
        print_error("perform_move top-left on 3x3", e)

    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.4",
    test_name="scramble is solvable (via find_solution)",
)
def question_2_4() -> bool:
    ok = True
    try:
        random.seed(521)
        p = create_puzzle(3, 3)
        p.scramble()
        sol = p.find_solution()
        if sol is None:
            ok = False
            print_fail("scramble -> find_solution exists", "non-None", sol)
        else:
            solved = _apply_moves_to_puzzle(p, sol).is_solved()
            if solved:
                print_pass("scramble -> solution solves")
            else:
                ok = False
                print_fail("scramble -> solution solves", True, solved)
    except Exception as e:
        ok = False
        print_error("scramble -> solution", e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.5",
    test_name="is_solved",
)
def question_2_5() -> bool:
    ok = True
    try:
        b = [[True, False], [False, True]]
        p = LightsOutPuzzle(b)
        if p.is_solved() is False:
            print_pass("is_solved false")
        else:
            ok = False
            print_fail("is_solved false", False, True)
    except Exception as e:
        ok = False
        print_error("is_solved false", e)

    try:
        b = [[False, False], [False, False]]
        p = LightsOutPuzzle(b)
        if p.is_solved() is True:
            print_pass("is_solved true")
        else:
            ok = False
            print_fail("is_solved true", True, False)
    except Exception as e:
        ok = False
        print_error("is_solved true", e)

    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.6",
    test_name="copy makes deep copy",
)
def question_2_6() -> bool:
    ok = True
    try:
        p = create_puzzle(3, 3)
        p2 = p.copy()
        if p.get_board() == p2.get_board():
            print_pass("copy equal initially")
        else:
            ok = False
            print_fail("copy equal initially", p.get_board(), p2.get_board())
    except Exception as e:
        ok = False
        print_error("copy equal initially", e)

    try:
        p = create_puzzle(3, 3)
        p2 = p.copy()
        p.perform_move(1, 1)
        if p.get_board() != p2.get_board():
            print_pass("modifying original does not affect copy")
        else:
            ok = False
            print_fail(
                "modifying original does not affect copy",
                "boards differ",
                "boards equal",
            )
    except Exception as e:
        ok = False
        print_error("modifying original does not affect copy", e)

    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.7",
    test_name="successors",
)
def question_2_7() -> bool:
    ok = True
    try:
        p = create_puzzle(2, 2)
        succ = list(p.successors())
        got = {((r, c), _board_to_tuple(np.get_board())) for (r, c), np in succ}
        expected = {
            ((0, 0), _board_to_tuple([[True, True], [True, False]])),
            ((0, 1), _board_to_tuple([[True, True], [False, True]])),
            ((1, 0), _board_to_tuple([[True, False], [True, True]])),
            ((1, 1), _board_to_tuple([[False, True], [True, True]])),
        }
        if got == expected:
            print_pass("successors 2x2 exact")
        else:
            ok = False
            print_fail("successors 2x2 exact", expected, got)
    except Exception as e:
        ok = False
        print_error("successors 2x2 exact", e)

    try:
        for i, expected_count in [(2, 6), (3, 12), (4, 20), (5, 30)]:
            p = create_puzzle(i, i + 1)
            count = len(list(p.successors()))
            name = f"successors count {i}x{i+1}"
            if count == expected_count:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected_count, count)
    except Exception as e:
        ok = False
        print_error("successors count series", e)

    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.8",
    test_name="find_solution",
)
def question_2_8() -> bool:
    ok = True
    try:
        p = create_puzzle(2, 3)
        for r in range(2):
            for c in range(3):
                p.perform_move(r, c)
        sol = p.find_solution()
        if sol is None:
            ok = False
            print_fail("find_solution 2x3 scrambled", "non-None", None)
        else:
            q = _apply_moves_to_puzzle(p, sol)
            solved = q.is_solved()
            length_ok = len(sol) == 2
            if solved and length_ok:
                print_pass("find_solution 2x3 scrambled -> solved optimally")
            elif solved and not length_ok:
                ok = False
                print_fail("find_solution 2x3 scrambled length", 2, len(sol))
            else:
                ok = False
                print_fail("find_solution 2x3 scrambled solves", True, False)
    except Exception as e:
        ok = False
        print_error("find_solution 2x3 scrambled", e)

    try:
        b = [[False, False, False], [False, False, False]]
        b[0][0] = True
        p = LightsOutPuzzle(b)
        sol = p.find_solution()
        if sol is None:
            print_pass("find_solution unsolvable returns None")
        else:
            ok = False
            print_fail("find_solution unsolvable returns None", None, sol)
    except Exception as e:
        ok = False
        print_error("find_solution unsolvable returns None", e)

    return ok


# ----------------------------
# Section 3 - Linear Disk Movement
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="3.1",
    test_name="solve_identical_disks",
)
def question_3_1() -> bool:
    ok = True
    cases = [
        ("len=4, n=2", 4, 2, 2, [2, 3]),
        ("len=5, n=2", 5, 2, 3, [3, 4]),
        ("len=4, n=3", 4, 3, 2, [1, 2, 3]),
        ("len=5, n=3", 5, 3, 4, [2, 3, 4]),
    ]
    for name, length, n, expected_len, expected_occ in cases:
        try:
            sol = solve_identical_disks(length, n)
            if sol is None:
                print_fail("solve_identical_disks", "non-None", sol)
                continue
            occ, valid = _simulate_identical(length, n, sol)
            length_ok = len(sol) == expected_len
            goal_ok = occ == expected_occ
            if valid and goal_ok and length_ok:
                print_pass(name)
            else:
                ok = False
                expected = {
                    "valid": True,
                    "occupied": expected_occ,
                    "length": expected_len,
                }
                got = {"valid": valid, "occupied": occ, "length": len(sol)}
                print_fail(name, expected, got)
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="3.2",
    test_name="solve_distinct_disks",
)
def question_3_2() -> bool:
    ok = True
    cases = [
        ("len=4, n=2", 4, 2, 3),
        ("len=5, n=2", 5, 2, 3),
        ("len=4, n=3", 4, 3, 6),
        ("len=5, n=3", 5, 3, 5),
    ]
    for name, length, n, expected_len in cases:
        try:
            sol = solve_distinct_disks(length, n)
            if sol is None:
                print_fail("solve_distinct_disks", "non-None", sol)
                continue
            state, valid = _simulate_distinct(length, n, sol)
            goal: list[int | None] = [None] * length
            for disk in range(1, n + 1):
                goal[length - disk] = disk
            goal_ok = state == goal
            length_ok = len(sol) == expected_len
            if valid and goal_ok and length_ok:
                print_pass(name)
            else:
                ok = False
                expected = {"valid": True, "goal_state": goal, "length": expected_len}
                got = {"valid": valid, "state": state, "length": len(sol)}
                print_fail(name, expected, got)
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok
