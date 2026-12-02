"""Starter interfaces for Homework 8's n-gram language model."""

from os import PathLike

Context = tuple[str, ...]


def tokenize(text: str) -> list[str]:
    ...


def ngrams(n: int, tokens: list[str]) -> list[tuple[Context, str]]:
    ...


class NgramModel:
    def __init__(self, n: int) -> None:
        ...

    def update(self, sentence: str) -> None:
        ...

    def prob(self, context: Context, token: str) -> float:
        ...

    def random_token(self, context: Context) -> str:
        ...

    def random_text(self, token_count: int) -> str:
        ...

    def perplexity(self, sentence: str) -> float:
        ...


def create_ngram_model(n: int, path: str | PathLike[str]) -> NgramModel:
    ...
