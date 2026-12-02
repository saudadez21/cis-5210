from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from typing import Any

import numpy as np
import pytest
from numpy.typing import NDArray

from homeworks.homework1.homework1 import (
    Polynomial,
    POS_tag,
    all_but_last,
    concatenate,
    copy,
    digits_to_words,
    every_other,
    extract_and_apply,
    no_vowels,
    normalize,
    prefixes,
    slices,
    sort_array,
    suffixes,
    to_mixed_case,
    transpose,
)

# Working with lists


@pytest.mark.parametrize(
    ("items", "predicate", "transform", "expected"),
    [
        pytest.param(
            [1, 2, 3, 4, 5, 6],
            lambda x: isinstance(x, int) and x % 2 == 0,
            lambda x: x * x,
            [4, 16, 36],
            id="square-even-numbers",
        ),
        pytest.param(
            ["a", "bb", "aa", "cab", ""],
            lambda x: isinstance(x, str) and "a" in x,
            len,
            [1, 2, 3],
            id="lengths-of-matching-strings",
        ),
        pytest.param(
            [0, 1, "", None, [], [1, 2], "ok"],
            lambda x: True,
            lambda x: x,
            [0, 1, "", None, [], [1, 2], "ok"],
            id="identity",
        ),
        pytest.param(
            [1, 2, 3], lambda x: False, lambda x: x + 1, [], id="no-match"
        ),
    ],
)
def test_extract_and_apply(
    items: list[Any],
    predicate: Callable[[Any], bool],
    transform: Callable[[Any], Any],
    expected: list[Any],
) -> None:
    assert extract_and_apply(items, predicate, transform) == expected


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        pytest.param([[1, 2], [3, 4]], [1, 2, 3, 4], id="lists"),
        pytest.param(["abc", (0, [0])], ["a", "b", "c", 0, [0]], id="mixed"),
        pytest.param([], [], id="empty-input"),
        pytest.param([[], ()], [], id="empty-sequences"),
        pytest.param([["x"], ""], ["x"], id="empty-string-in-input"),
    ],
)
def test_concatenate(items: list[Iterable[Any]], expected: list[Any]) -> None:
    assert concatenate(items) == expected


@pytest.mark.parametrize(
    ("matrix", "expected"),
    [
        ([[1, 2, 3]], [[1], [2], [3]]),
        ([[1, 2], [3, 4], [5, 6]], [[1, 3, 5], [2, 4, 6]]),
        ([[1, 2], [3, 4]], [[1, 3], [2, 4]]),
    ],
    ids=["row-vector", "rectangular", "square"],
)
def test_transpose(matrix: list[list[int]], expected: list[list[int]]) -> None:
    original = [row[:] for row in matrix]
    assert transpose(matrix) == expected
    assert matrix == original, "Transposing must leave the input intact"


# Sequence slicing


@pytest.mark.parametrize("items", ["abc", (1, 2, 3), [0, 0, 0]])
def test_copy(items: Sequence[Any]) -> None:
    result = copy(items)
    assert result == items
    if isinstance(items, list):
        assert result is not items


@pytest.mark.parametrize(
    ("items", "expected"),
    [("abc", "ab"), ((1, 2, 3), (1, 2)), ("", ""), ([], []), ([42], [])],
)
def test_all_but_last(items: Sequence[Any], expected: Sequence[Any]) -> None:
    assert all_but_last(items) == expected


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([1, 2, 3, 4, 5], [1, 3, 5]),
        ("abcde", "ace"),
        ([], []),
        ([1, 2, 3, 4, 5, 6], [1, 3, 5]),
        ("abcdef", "ace"),
        ((0, 1, 2, 3, 4, 5, 6), (0, 2, 4, 6)),
    ],
)
def test_every_other(items: Sequence[Any], expected: Sequence[Any]) -> None:
    assert every_other(items) == expected


# Combinatorial generators


def count_sequences(
    sequences: Iterable[Sequence[Any]],
) -> Counter[tuple[type[Sequence[Any]], tuple[Any, ...]]]:
    return Counter((type(seq), tuple(seq)) for seq in sequences)


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([1, 2, 3], [[], [1], [1, 2], [1, 2, 3]]),
        ("abc", ["", "a", "ab", "abc"]),
    ],
    ids=["list", "string"],
)
def test_prefixes(items: Sequence[Any], expected: list[Sequence[Any]]) -> None:
    assert count_sequences(prefixes(items)) == count_sequences(expected)


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([1, 2, 3], [[1, 2, 3], [2, 3], [3], []]),
        ("abc", ["abc", "bc", "c", ""]),
    ],
    ids=["list", "string"],
)
def test_suffixes(items: Sequence[Any], expected: list[Sequence[Any]]) -> None:
    assert count_sequences(suffixes(items)) == count_sequences(expected)


@pytest.mark.parametrize(
    ("items", "expected"),
    [
        ([1, 2, 3], [[1], [1, 2], [1, 2, 3], [2], [2, 3], [3]]),
        ("abc", ["a", "ab", "abc", "b", "bc", "c"]),
    ],
    ids=["list", "string"],
)
def test_slices(items: Sequence[Any], expected: list[Sequence[Any]]) -> None:
    assert count_sequences(slices(items)) == count_sequences(expected)


# Text processing


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("This is an example.", "this is an example."),
        (" EXTRA SPACE ", "extra space"),
        ("  EXTRA   SPACE  ", "extra space"),
        (" a\tb\nc ", "a b c"),
        ("", ""),
    ],
)
def test_normalize(text: str, expected: str) -> None:
    assert normalize(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("This Is An Example.", "Ths s n xmpl."),
        ("We love Python!", "W lv Pythn!"),
        ("yYy", "yYy"),
        ("", ""),
    ],
)
def test_no_vowels(text: str, expected: str) -> None:
    assert no_vowels(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Zip Code: 19104", "one nine one zero four"),
        ("Pi is 3.1415...", "three one four one five"),
        ("abc", ""),
        ("Room #20B, ext. 007", "two zero zero zero seven"),
    ],
)
def test_digits_to_words(text: str, expected: str) -> None:
    assert digits_to_words(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("to_mixed_case", "toMixedCase"),
        ("__EXAMPLE__NAME__", "exampleName"),
        ("____", ""),
        ("already", "already"),
        ("___a__b__c___", "aBC"),
    ],
)
def test_to_mixed_case(text: str, expected: str) -> None:
    assert to_mixed_case(text) == expected


# Polynomials


@pytest.mark.parametrize("terms", [[(2, 1), (1, 0)], ((2, 1), (1, 0))])
def test_get_polynomial(terms: Sequence[tuple[int, int]]) -> None:
    assert Polynomial(terms).get_polynomial() == ((2, 1), (1, 0))


def test_polynomial_negation() -> None:
    p = Polynomial([(2, 1), (1, 0)])
    negative = -p
    assert Counter(negative.get_polynomial()) == Counter([(-2, 1), (-1, 0)])
    assert Counter((-negative).get_polynomial()) == Counter([(2, 1), (1, 0)])


def test_polynomial_addition() -> None:
    p = Polynomial([(2, 1), (1, 0)])
    assert Counter((p + p).get_polynomial()) == Counter(
        [(2, 1), (1, 0), (2, 1), (1, 0)]
    )
    q = Polynomial([(4, 3), (3, 2)])
    assert Counter((p + q).get_polynomial()) == Counter(
        [(2, 1), (1, 0), (4, 3), (3, 2)]
    )


def test_polynomial_subtraction() -> None:
    p = Polynomial([(2, 1), (1, 0)])
    assert Counter((p - p).get_polynomial()) == Counter(
        [(2, 1), (1, 0), (-2, 1), (-1, 0)]
    )
    q = Polynomial([(4, 3), (3, 2)])
    assert Counter((p - q).get_polynomial()) == Counter(
        [(2, 1), (1, 0), (-4, 3), (-3, 2)]
    )


def test_polynomial_multiplication() -> None:
    p = Polynomial([(2, 1), (1, 0)])
    q = Polynomial([(4, 3), (3, 2)])
    assert Counter((p * p).get_polynomial()) == Counter(
        [(4, 2), (2, 1), (2, 1), (1, 0)]
    )
    assert Counter((p * q).get_polynomial()) == Counter(
        [(8, 4), (6, 3), (4, 3), (3, 2)]
    )


def rendered_terms(polynomial: str) -> Counter[str]:
    """Compare printed terms while allowing any order."""
    return Counter(polynomial.replace(" - ", " + -").split(" + "))


def test_polynomial_handout_example() -> None:
    p = Polynomial([(2, 1), (1, 0)])
    q = Polynomial([(2, 1), (-1, 0)])
    assert str(p) == "2x + 1"
    assert str(q) == "2x - 1"

    result = p * p + q * q - p * q
    assert rendered_terms(str(result)) == rendered_terms(
        "4x^2 + 2x + 2x + 1 + 4x^2 - 2x - 2x + 1 - 4x^2 + 2x - 2x + 1"
    )
    result.simplify()
    assert str(result) == "4x^2 + 3"
    assert [result(x) for x in range(-4, 5)] == [
        67,
        39,
        19,
        7,
        3,
        7,
        19,
        39,
        67,
    ]


def test_polynomial_evaluation() -> None:
    p = Polynomial([(2, 1), (1, 0)])
    assert [p(x) for x in range(5)] == [1, 3, 5, 7, 9]
    q = -(p * p) + p
    assert [q(x) for x in range(5)] == [0, -6, -20, -42, -72]


def test_polynomial_simplification() -> None:
    p = Polynomial([(2, 1), (1, 0)])
    q = -p + (p * p)
    q.simplify()
    assert q.get_polynomial() == ((4, 2), (2, 1))

    q = p - p
    q.simplify()
    assert q.get_polynomial() == ((0, 0),)


def test_simplified_polynomial_rendering() -> None:
    p = Polynomial([(1, 1), (1, 0)])
    for polynomial, expected in (
        (p, "x + 1"),
        (p + p, "2x + 2"),
        (-p, "-x - 1"),
        (-p - p, "-2x - 2"),
        (p * p, "x^2 + 2x + 1"),
    ):
        polynomial.simplify()
        assert str(polynomial) == expected


def test_unsimplified_polynomial_rendering() -> None:
    p = Polynomial([(0, 1), (2, 3)])
    assert str(p) == "0x + 2x^3"
    assert rendered_terms(str(p * p)) == rendered_terms(
        "0x^2 + 0x^4 + 0x^4 + 4x^6"
    )
    assert rendered_terms(str(-p * p)) == rendered_terms(
        "0x^2 + 0x^4 + 0x^4 - 4x^6"
    )

    q = Polynomial([(1, 1), (2, 3)])
    assert str(q) == "x + 2x^3"
    assert rendered_terms(str(q * q)) == rendered_terms(
        "x^2 + 2x^4 + 2x^4 + 4x^6"
    )
    assert rendered_terms(str(-q * q)) == rendered_terms(
        "-x^2 - 2x^4 - 2x^4 - 4x^6"
    )


# Python packages


@pytest.mark.parametrize(
    "matrices",
    [
        [
            np.array([[1, 2], [3, 4]]),
            np.array([[5, 6, 7], [7, 8, 9], [0, -1, -2]]),
        ],
        [np.array([[10.0, -10.0, 0.0]]), np.array([[3], [3], [2], [2], [2]])],
        [np.array([[42]])],
    ],
    ids=["handout", "mixed-dtypes-and-shapes", "single-matrix"],
)
def test_sort_array(matrices: list[NDArray[Any]]) -> None:
    expected = np.sort(
        np.concatenate([m.ravel() for m in matrices]).astype(int)
    )[::-1]
    result = sort_array(matrices)
    assert isinstance(result, np.ndarray)
    assert result.ndim == 1
    assert np.issubdtype(result.dtype, np.integer)
    np.testing.assert_array_equal(result, expected)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (
            "The Force will be with you. Always.",
            [("force", "NN"), ("always", "RB")],
        ),
        ("the and or, but!!!", []),
    ],
    ids=["handout", "stopwords-only"],
)
def test_pos_tag(text: str, expected: list[tuple[str, str]]) -> None:
    assert POS_tag(text) == expected


def test_pos_tag_lowercases_and_removes_punctuation() -> None:
    result = POS_tag("Hello, WORLD!!!")
    assert [token for token, _ in result] == ["hello", "world"]
    assert all(
        isinstance(tag, str) and tag.isalpha() and tag.isupper()
        for _, tag in result
    )
