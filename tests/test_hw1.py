#!/usr/bin/env python3

# ruff: noqa: I001
# fmt: off
from homeworks.homework1 import (
    # Section 2
    extract_and_apply,
    concatenate,
    transpose,
    # Section 3
    copy,
    all_but_last,
    every_other,
    # Section 4
    prefixes,
    suffixes,
    slices,
    # Section 5
    normalize,
    no_vowels,
    digits_to_words,
    to_mixed_case,
    # Section 6
    Polynomial,
    # Section 7
    sort_array,
    POS_tag,
)
# fmt: on

import ast
import inspect
from collections.abc import Callable, Iterable, Sequence
from typing import Any, TypeVar

import numpy as np

from .register import register_testcase
from .ui import print_error, print_fail, print_pass

HOMEWORK_KEY = "hw1"

T = TypeVar("T")
U = TypeVar("U")


# ---------- helpers ----------
def _get_func_node(source: str) -> ast.FunctionDef | ast.AsyncFunctionDef:
    module = ast.parse(source)
    node = module.body[0]
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
        return node
    raise TypeError("Expected a top-level function definition")


def count_function_statements(func: Any) -> int:
    """
    Count AST statements in the function body, ignoring a leading docstring.
    """
    node = _get_func_node(inspect.getsource(func))
    body = list(node.body)
    if body and isinstance(body[0], ast.Expr):
        v = getattr(body[0], "value", None)
        if isinstance(v, ast.Constant) and isinstance(v.value, str):
            body = body[1:]
    return len(body)


def extract_and_apply_ref(
    lst: Sequence[T],
    p: Callable[[T], bool],
    f: Callable[[T], U],
) -> list[U]:
    result: list[U] = []
    for x in lst:
        if p(x):
            result.append(f(x))
    return result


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


# ----------------------------
# Section 2 - Working with Lists
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.1",
    test_name="extract_and_apply",
)
def question_2_1() -> bool:
    """
    Compare result of `extract_and_apply` vs `extract_and_apply_ref`.
    """
    ok = True

    # Style check: exactly one AST statement in the body
    try:
        nstmts = count_function_statements(extract_and_apply)
        if nstmts == 1:
            print_pass("one-statement implementation")
        else:
            ok = False
            print_fail("one-statement implementation", 1, nstmts)
    except Exception as e:
        ok = False
        print_error("one-statement implementation (introspection)", e)

    cases: list[tuple[str, list[Any], Callable[[Any], bool], Callable[[Any], Any]]] = [
        (
            "evens squared",
            [1, 2, 3, 4, 5, 6],
            lambda x: isinstance(x, int) and x % 2 == 0,
            lambda x: x * x,
        ),
        (
            "strings containing 'a' -> len",
            ["a", "bb", "aa", "cab", ""],
            lambda x: isinstance(x, str) and "a" in x,
            len,
        ),
        (
            "all -> identity",
            [0, 1, "", None, [], [1, 2], "ok"],
            lambda x: True,
            lambda x: x,
        ),
        (
            "none -> f never called",
            [1, 2, 3],
            lambda x: False,
            lambda x: x + 1,
        ),
    ]
    for name, lst, p, f in cases:
        try:
            expected = extract_and_apply_ref(lst, p, f)
            got = extract_and_apply(lst, p, f)
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
        except Exception as e:
            ok = False
            print_error(name, e)

    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.2",
    test_name="concatenate",
)
def question_2_2() -> bool:
    cases: list[tuple[str, Any, Any]] = [
        ("example 1", [[1, 2], [3, 4]], [1, 2, 3, 4]),
        ("example 2", ["abc", (0, [0])], ["a", "b", "c", 0, [0]]),
        ("empty outer", [], []),
        ("empty inners", [[], ()], []),
        ("mixed with empty string", [["x"], ""], ["x"]),
    ]
    return run_cases(concatenate, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="2.3",
    test_name="transpose",
)
def question_2_3() -> bool:
    ok = True
    cases: list[tuple[str, list[list[int]], list[list[int]]]] = [
        ("row vector", [[1, 2, 3]], [[1], [2], [3]]),
        ("rectangular", [[1, 2], [3, 4], [5, 6]], [[1, 3, 5], [2, 4, 6]]),
        ("square", [[1, 2], [3, 4]], [[1, 3], [2, 4]]),
    ]
    for name, mat, expected in cases:
        try:
            original = [row[:] for row in mat]
            got = transpose(mat)
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
            if mat != original:
                ok = False
                print_fail(name + " (input modified)", original, mat)
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok


# ----------------------------
# Section 3 - Sequence Slicing
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="3.1",
    test_name="copy",
)
def question_3_1() -> bool:
    ok = True
    cases: list[tuple[str, Any, Any]] = [
        ("string", "abc", "abc"),
        ("tuple", (1, 2, 3), (1, 2, 3)),
        ("list", [0, 0, 0], [0, 0, 0]),
    ]
    for name, arg, expected in cases:
        try:
            got = copy(arg)
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
            if isinstance(arg, list) and got is arg:
                ok = False
                print_fail(name + " (new object)", "different object", "same object")
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="3.2",
    test_name="all_but_last",
)
def question_3_2() -> bool:
    cases: list[tuple[str, Any, Any]] = [
        ("string", "abc", "ab"),
        ("tuple", (1, 2, 3), (1, 2)),
        ("empty string", "", ""),
        ("empty list", [], []),
        ("singleton list", [42], []),
    ]
    return run_cases(all_but_last, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="3.3",
    test_name="every_other",
)
def question_3_3() -> bool:
    cases: list[tuple[str, Any, Any]] = [
        ("list odd length", [1, 2, 3, 4, 5], [1, 3, 5]),
        ("string odd length", "abcde", "ace"),
        ("empty list", [], []),
        ("list even length", [1, 2, 3, 4, 5, 6], [1, 3, 5]),
        ("string even length", "abcdef", "ace"),
        ("tuple", (0, 1, 2, 3, 4, 5, 6), (0, 2, 4, 6)),
    ]
    return run_cases(every_other, cases)


# ----------------------------
# Section 4 - Combinatorial Generators
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="4.1",
    test_name="prefixes/suffixes",
)
def question_4_1() -> bool:
    ok = True
    cases: list[tuple[str, Callable[[Any], Any], Any]] = [
        (
            "prefixes(list)",
            lambda _: list(prefixes([1, 2, 3])),
            [[], [1], [1, 2], [1, 2, 3]],
        ),
        (
            "suffixes(list)",
            lambda _: list(suffixes([1, 2, 3])),
            [[1, 2, 3], [2, 3], [3], []],
        ),
        (
            "prefixes(str)",
            lambda _: list(prefixes("abc")),
            ["", "a", "ab", "abc"],
        ),
        (
            "suffixes(str)",
            lambda _: list(suffixes("abc")),
            ["abc", "bc", "c", ""],
        ),
    ]
    for name, thunk, expected in cases:
        try:
            got = thunk(None)
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="4.2",
    test_name="slices",
)
def question_4_2() -> bool:
    ok = True
    cases: list[tuple[str, Any, Any]] = [
        ("slices(list)", [1, 2, 3], [[1], [1, 2], [1, 2, 3], [2], [2, 3], [3]]),
        ("slices(str)", "abc", ["a", "ab", "abc", "b", "bc", "c"]),
    ]
    for name, arg, expected in cases:
        try:
            got = list(slices(arg))
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok


# ----------------------------
# Section 5 - Text Processing
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="5.1",
    test_name="normalize",
)
def question_5_1() -> bool:
    cases: list[tuple[str, str, str]] = [
        ("example 1", "This is an example.", "this is an example."),
        ("extra spaces", "  EXTRA   SPACE  ", "extra space"),
        ("tabs/newlines", " a\tb\nc ", "a b c"),
        ("empty", "", ""),
    ]
    return run_cases(normalize, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="5.2",
    test_name="no_vowels",
)
def question_5_2() -> bool:
    cases: list[tuple[str, str, str]] = [
        ("example 1", "This Is An Example.", "Ths s n xmpl."),
        ("example 2", "We love Python!", "W lv Pythn!"),
        ("y not vowel", "yYy", "yYy"),
        ("empty", "", ""),
    ]
    return run_cases(no_vowels, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="5.3",
    test_name="digits_to_words",
)
def question_5_3() -> bool:
    cases: list[tuple[str, str, str]] = [
        ("zipcode", "Zip Code: 19104", "one nine one zero four"),
        ("pi digits", "Pi is 3.1415...", "three one four one five"),
        ("no digits", "abc", ""),
        ("mixed", "Room #20B, ext. 007", "two zero zero zero seven"),
    ]
    return run_cases(digits_to_words, cases)


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="5.4",
    test_name="to_mixed_case",
)
def question_5_4() -> bool:
    cases: list[tuple[str, str, str]] = [
        ("example 1", "to_mixed_case", "toMixedCase"),
        ("example 2", "__EXAMPLE__NAME__", "exampleName"),
        ("only underscores", "____", ""),
        ("single word", "already", "already"),
        ("multiple underscores", "___a__b__c___", "aBC"),
    ]
    return run_cases(to_mixed_case, cases)


# ----------------------------
# Section 6 - Polynomials
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.1",
    test_name="__init__/get_polynomial",
)
def question_6_1() -> bool:
    ok = True
    cases: list[tuple[str, Any, tuple[tuple[int, int], ...]]] = [
        ("list input -> tuple internal", [(2, 1), (1, 0)], ((2, 1), (1, 0))),
        ("tuple input -> tuple internal", ((2, 1), (1, 0)), ((2, 1), (1, 0))),
    ]
    for name, raw, expected in cases:
        try:
            p = Polynomial(raw)
            got = p.get_polynomial()
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
        except Exception as e:
            ok = False
            print_error(name, e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.2",
    test_name="__neg__",
)
def question_6_2() -> bool:
    ok = True
    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = -p
        exp = ((-2, 1), (-1, 0))
        got = q.get_polynomial()
        if got == exp:
            print_pass("negation")
        else:
            ok = False
            print_fail("negation", exp, got)
    except Exception as e:
        ok = False
        print_error("__neg__", e)

    try:
        p = Polynomial([(2, 1), (1, 0)])
        q2 = -(-p)  # noqa: B002
        exp2 = ((2, 1), (1, 0))
        got2 = q2.get_polynomial()
        if got2 == exp2:
            print_pass("double negation")
        else:
            ok = False
            print_fail("double negation", exp2, got2)
    except Exception as e:
        ok = False
        print_error("double negation", e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.3",
    test_name="__add__",
)
def question_6_3() -> bool:
    ok = True
    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = p + p
        exp = ((2, 1), (1, 0), (2, 1), (1, 0))
        got = q.get_polynomial()
        if got == exp:
            print_pass("self add")
        else:
            ok = False
            print_fail("self add", exp, got)
    except Exception as e:
        ok = False
        print_error("__add__ self", e)

    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = Polynomial([(4, 3), (3, 2)])
        r = p + q
        exp = ((2, 1), (1, 0), (4, 3), (3, 2))
        got = r.get_polynomial()
        if got == exp:
            print_pass("add different")
        else:
            ok = False
            print_fail("add different", exp, got)
    except Exception as e:
        ok = False
        print_error("__add__ different", e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.4",
    test_name="__sub__",
)
def question_6_4() -> bool:
    ok = True
    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = p - p
        exp = ((2, 1), (1, 0), (-2, 1), (-1, 0))
        got = q.get_polynomial()
        if got == exp:
            print_pass("self sub")
        else:
            ok = False
            print_fail("self sub", exp, got)
    except Exception as e:
        ok = False
        print_error("__sub__ self", e)

    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = Polynomial([(4, 3), (3, 2)])
        r = p - q
        exp = ((2, 1), (1, 0), (-4, 3), (-3, 2))
        got = r.get_polynomial()
        if got == exp:
            print_pass("sub different")
        else:
            ok = False
            print_fail("sub different", exp, got)
    except Exception as e:
        ok = False
        print_error("__sub__ different", e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.5",
    test_name="__mul__",
)
def question_6_5() -> bool:
    ok = True
    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = p * p
        exp_terms = {(4, 2), (2, 1), (2, 1), (1, 0)}
        got_terms = set(q.get_polynomial())
        if got_terms == {(4, 2), (2, 1), (1, 0)}:
            print_pass("mul self (terms present)")
        else:
            missing = {(4, 2), (2, 1), (1, 0)} - got_terms
            if not missing:
                print_pass("mul self (distinct terms present)")
            else:
                ok = False
                print_fail(
                    "mul self (distinct terms present)", exp_terms, q.get_polynomial()
                )
    except Exception as e:
        ok = False
        print_error("__mul__ self", e)

    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = Polynomial([(4, 3), (3, 2)])
        r = p * q
        got_terms = set(r.get_polynomial())
        expected_contains = {(8, 4), (6, 3), (4, 3), (3, 2)}
        if expected_contains.issubset(got_terms):
            print_pass("mul different (terms present)")
        else:
            ok = False
            print_fail("mul different (terms present)", expected_contains, got_terms)
    except Exception as e:
        ok = False
        print_error("__mul__ different", e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.6",
    test_name="__call__",
)
def question_6_6() -> bool:
    ok = True
    try:
        p = Polynomial([(2, 1), (1, 0)])  # 2x + 1
        exp = [1, 3, 5, 7, 9]
        got = [p(x) for x in range(5)]
        if got == exp:
            print_pass("evaluate 2x+1")
        else:
            ok = False
            print_fail("evaluate 2x+1", exp, got)
    except Exception as e:
        ok = False
        print_error("__call__ 2x+1", e)

    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = -(p * p) + p  # -(2x+1)^2 + (2x+1)
        exp = [0, -6, -20, -42, -72]
        got = [q(x) for x in range(5)]
        if got == exp:
            print_pass("evaluate composite")
        else:
            ok = False
            print_fail("evaluate composite", exp, got)
    except Exception as e:
        ok = False
        print_error("__call__ composite", e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.7",
    test_name="simplify",
)
def question_6_7() -> bool:
    ok = True
    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = -p + (p * p)  # (-2,1),(-1,0),(4,2),(2,1),(2,1),(1,0)
        q.simplify()
        got = q.get_polynomial()
        exp: Any = ((4, 2), (2, 1))
        if got == exp:
            print_pass("combine and sort")
        else:
            ok = False
            print_fail("combine and sort", exp, got)
    except Exception as e:
        ok = False
        print_error("simplify combine", e)

    try:
        p = Polynomial([(2, 1), (1, 0)])
        q = p - p
        q.simplify()
        got = q.get_polynomial()
        exp = ((0, 0),)
        if got == exp:
            print_pass("all cancel -> zero poly")
        else:
            ok = False
            print_fail("all cancel -> zero poly", exp, got)
    except Exception as e:
        ok = False
        print_error("simplify zero", e)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="6.8",
    test_name="__str__",
)
def question_6_8() -> bool:
    ok = True
    try:
        p = Polynomial([(1, 1), (1, 0)])  # x + 1
        qs = (p, p + p, -p, -p - p, p * p)
        expected = [
            "x + 1",
            "2x + 2",
            "-x - 1",
            "-2x - 2",
            "x^2 + 2x + 1",
        ]
        for idx, q in enumerate(qs, start=1):
            q.simplify()
            got = str(q)
            exp = expected[idx - 1]
            if got == exp:
                print_pass(f"A{idx}: simplified")
            else:
                ok = False
                print_fail(f"A{idx}: simplified", exp, got)
    except Exception as e:
        ok = False
        print_error("__str__ basic", e)

    try:
        p = Polynomial([(0, 1), (2, 3)])
        got = str(p)
        exp = "0x + 2x^3"
        if got == exp:
            print_pass("B1: p string")
        else:
            ok = False
            print_fail("B1: p string", exp, got)

        got = str(p * p)
        exp = "0x^2 + 0x^4 + 0x^4 + 4x^6"
        if got == exp:
            print_pass("B2: p*p string")
        else:
            ok = False
            print_fail("B2: p*p string", exp, got)

        got = str(-p * p)
        exp = "0x^2 + 0x^4 + 0x^4 - 4x^6"
        if got == exp:
            print_pass("B3: -p*p string")
        else:
            ok = False
            print_fail("B3: -p*p string", exp, got)
    except Exception as e:
        ok = False
        print_error("B: zero-coeff block", e)

    try:
        q = Polynomial([(1, 1), (2, 3)])
        got = str(q)
        exp = "x + 2x^3"
        if got == exp:
            print_pass("C1: q string")
        else:
            ok = False
            print_fail("C1: q string", exp, got)

        got = str(q * q)
        exp = "x^2 + 2x^4 + 2x^4 + 4x^6"
        if got == exp:
            print_pass("C2: q*q string")
        else:
            ok = False
            print_fail("C2: q*q string", exp, got)

        got = str(-q * q)
        exp = "-x^2 - 2x^4 - 2x^4 - 4x^6"
        if got == exp:
            print_pass("C3: -q*q string")
        else:
            ok = False
            print_fail("C3: -q*q string", exp, got)
    except Exception as e:
        ok = False
        print_error("C: mixed block", e)
    return ok


# ----------------------------
# Section 7 - Python Packages
# ----------------------------


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="7.1",
    test_name="sort_array",
)
def question_7_1() -> bool:
    ok = True

    def check_case(name: str, matrices: list[np.ndarray]) -> None:
        nonlocal ok
        try:
            res = sort_array(matrices)
            if not isinstance(res, np.ndarray):
                ok = False
                print_fail(name + " (type)", "np.ndarray", type(res).__name__)
                return
            if res.ndim != 1:
                ok = False
                print_fail(name + " (ndim)", 1, res.ndim)
            if not np.issubdtype(res.dtype, np.integer):
                ok = False
                print_fail(name + " (dtype integer)", "integer dtype", str(res.dtype))
            flat = np.concatenate([m.ravel() for m in matrices]).astype(int)
            exp = np.sort(flat)[::-1]
            if not (res.size == 0 or np.all(res[:-1] >= res[1:])):
                ok = False
                print_fail(name + " (sorted decreasing)", "non-increasing", res)
            if res.shape != exp.shape or not np.array_equal(res, exp):
                ok = False
                print_fail(name + " (values)", exp, res)
            else:
                print_pass(name)
        except Exception as e:
            ok = False
            print_error(name, e)

    cases: list[tuple[str, list[np.ndarray]]] = [
        (
            "example",
            [np.array([[1, 2], [3, 4]]), np.array([[5, 6, 7], [7, 8, 9], [0, -1, -2]])],
        ),
        (
            "mixed dtypes/shapes",
            [np.array([[10.0, -10.0, 0.0]]), np.array([[3], [3], [2], [2], [2]])],
        ),
        ("single matrix", [np.array([[42]])]),
    ]
    for name, mats in cases:
        check_case(name, mats)
    return ok


@register_testcase(
    hw_keys=[HOMEWORK_KEY],
    test_idx="7.2",
    test_name="POS_tag",
)
def question_7_2() -> bool:
    ok = True
    cases: list[tuple[str, Callable[[], Any], Any]] = [
        (
            "sample exact",
            lambda: POS_tag("The Force will be with you. Always."),
            [("force", "NN"), ("always", "RB")],
        ),
        ("stopwords only -> empty", lambda: POS_tag("the and or, but!!!"), []),
    ]
    for name, thunk, expected in cases:
        try:
            got = thunk()
            if got == expected:
                print_pass(name)
            else:
                ok = False
                print_fail(name, expected, got)
        except LookupError as e:
            ok = False
            print_error(name + " (NLTK data missing)", e)
        except Exception as e:
            ok = False
            print_error(name, e)

    # Lowercasing + punctuation removal & tag format
    try:
        sent = "Hello, WORLD!!!"
        got = POS_tag(sent)
        tokens = [t for (t, _) in got]
        tags = [tag for (_, tag) in got]
        expected_tokens = ["hello", "world"]
        if tokens == expected_tokens and all(
            isinstance(tag, str) and tag.isalpha() and tag.isupper() for tag in tags
        ):
            print_pass("lowercase + punct removal + tags present")
        else:
            ok = False
            print_fail(
                "lowercase + punct removal + tags present",
                f"tokens {expected_tokens} with uppercase tag strings",
                f"tokens {tokens}, tags {tags}",
            )
    except Exception as e:
        ok = False
        print_error("lowercase + punct removal", e)

    return ok
