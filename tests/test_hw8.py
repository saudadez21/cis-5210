import random
from collections.abc import Iterator
from math import isclose
from pathlib import Path

import pytest

from homeworks.homework8.homework8 import (
    NgramModel,
    create_ngram_model,
    ngrams,
    tokenize,
)

CORPUS_PATH = (
    Path(__file__).resolve().parents[1]
    / "homeworks"
    / "homework8"
    / "sample_corpus.txt"
)


def build_example_model(n: int) -> NgramModel:
    """Train the toy model used in the handout."""
    model = NgramModel(n)
    model.update("a b c d")
    model.update("a b a b")
    return model


@pytest.fixture
def preserve_random_state() -> Iterator[None]:
    state = random.getstate()
    yield
    random.setstate(state)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        (" This is an example. ", ["This", "is", "an", "example", "."]),
        (
            "'Medium-rare,' she said.",
            ["'", "Medium", "-", "rare", ",", "'", "she", "said", "."],
        ),
        ("", []),
        ("Wow!!!", ["Wow", "!", "!", "!"]),
    ],
    ids=["whitespace", "punctuation", "empty", "repeated-punctuation"],
)
def test_tokenize(text: str, expected: list[str]) -> None:
    assert tokenize(text) == expected


@pytest.mark.parametrize(
    ("n", "tokens", "expected"),
    [
        (1, ["a", "b", "c"], [((), "a"), ((), "b"), ((), "c"), ((), "<END>")]),
        (
            2,
            ["a", "b", "c"],
            [
                (("<START>",), "a"),
                (("a",), "b"),
                (("b",), "c"),
                (("c",), "<END>"),
            ],
        ),
        (
            3,
            ["a", "b", "c"],
            [
                (("<START>", "<START>"), "a"),
                (("<START>", "a"), "b"),
                (("a", "b"), "c"),
                (("b", "c"), "<END>"),
            ],
        ),
        (1, [], [((), "<END>")]),
    ],
    ids=["unigram", "bigram", "trigram", "empty"],
)
def test_ngrams(
    n: int, tokens: list[str], expected: list[tuple[tuple[str, ...], str]]
) -> None:
    assert ngrams(n, tokens) == expected


@pytest.mark.parametrize(
    ("n", "context", "token", "probability"),
    [
        (1, (), "a", 0.3),
        (1, (), "c", 0.1),
        (1, (), "<END>", 0.2),
        (2, ("<START>",), "a", 1.0),
        (2, ("b",), "c", 1.0 / 3.0),
    ],
    ids=["unigram-a", "unigram-c", "unigram-end", "bigram-start", "bigram-c"],
)
def test_token_probability(
    n: int, context: tuple[str, ...], token: str, probability: float
) -> None:
    assert isclose(
        build_example_model(n).prob(context, token), probability, abs_tol=1e-12
    )


def test_probability_of_unseen_token() -> None:
    assert build_example_model(2).prob(("a",), "x") == 0.0


@pytest.mark.usefixtures("preserve_random_state")
def test_random_token_unigram() -> None:
    model = build_example_model(1)
    random.seed(1)
    # fmt: off
    assert [model.random_token(()) for _ in range(25)] == [
        "<END>", "c", "b", "a", "a", "a", "b", "b", "<END>",
        "<END>", "c", "a", "b", "<END>", "a", "b", "a", "d",
        "d", "<END>", "<END>", "b", "d", "a", "a",
    ]
    # fmt: on


@pytest.mark.usefixtures("preserve_random_state")
def test_random_token_bigram() -> None:
    model = build_example_model(2)
    random.seed(2)
    assert [model.random_token(("<START>",)) for _ in range(6)] == ["a"] * 6
    assert [model.random_token(("b",)) for _ in range(6)] == [
        "c",
        "<END>",
        "a",
        "a",
        "a",
        "<END>",
    ]


@pytest.mark.usefixtures("preserve_random_state")
@pytest.mark.parametrize(
    ("n", "seed", "count", "expected"),
    [
        (1, 1, 13, "<END> c b a a a b b <END> <END> c a b"),
        (2, 2, 15, "a b <END> a b c d <END> a b a b a b c"),
    ],
    ids=["unigram", "bigram"],
)
def test_random_text(n: int, seed: int, count: int, expected: str) -> None:
    model = build_example_model(n)
    random.seed(seed)
    assert model.random_text(count) == expected


@pytest.mark.usefixtures("preserve_random_state")
def test_create_unigram_model_from_sample_corpus() -> None:
    model = create_ngram_model(1, CORPUS_PATH)
    assert isinstance(model, NgramModel)
    assert len(model.random_text(10).split()) == 10


@pytest.mark.usefixtures("preserve_random_state")
def test_create_bigram_model_starts_at_sentence_boundary() -> None:
    model = create_ngram_model(2, CORPUS_PATH)
    tokens = model.random_text(5).split()
    assert len(tokens) == 5
    assert model.prob(("<START>",), tokens[0]) > 0.0


def test_create_ngram_model_treats_each_line_as_a_sentence() -> None:
    model = create_ngram_model(2, CORPUS_PATH)
    assert isclose(model.prob(("<START>",), "the"), 2 / 3, abs_tol=1e-12)
    assert isclose(model.prob(("<START>",), "a"), 1 / 3, abs_tol=1e-12)
    assert isclose(model.prob((".",), "<END>"), 1.0, abs_tol=1e-12)
    assert isclose(model.prob((".",), "the"), 0.0, abs_tol=1e-12)


@pytest.mark.usefixtures("preserve_random_state")
def test_frankenstein_examples() -> None:
    corpus = CORPUS_PATH.with_name("frankenstein.txt")
    random.seed(5210)
    for n in range(1, 5):
        model = create_ngram_model(n, corpus)
        tokens = model.random_text(15).split()
        assert len(tokens) == 15, n
        start = ("<START>",) * (n - 1)
        context = start
        for token in tokens:
            assert model.prob(context, token) > 0, (n, context, token)
            if token == "<END>":
                context = start
            elif n > 1:
                context = (*context, token)[1:]


@pytest.mark.parametrize(
    ("n", "expected"),
    [(1, 3.815714141844439), (2, 1.4422495703074083)],
    ids=["unigram", "bigram"],
)
def test_perplexity(n: int, expected: float) -> None:
    model = build_example_model(n)
    assert isclose(model.perplexity("a b"), expected, abs_tol=1e-12)
