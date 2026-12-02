"""Starter interfaces for the perceptrons assignment."""

from collections.abc import Sequence

type Measurements = tuple[float, float, float, float]
type Pixels = tuple[int, ...]
type Point2D = tuple[float, float]
type Point3D = tuple[float, float, float]


class BinaryPerceptron[Feature]:
    def __init__(
        self,
        examples: Sequence[tuple[dict[Feature, float], bool]],
        iterations: int,
    ) -> None:
        ...

    def predict(self, x: dict[Feature, float]) -> bool:
        ...


class MulticlassPerceptron[Feature, Label]:
    def __init__(
        self,
        examples: Sequence[tuple[dict[Feature, float], Label]],
        iterations: int,
    ) -> None:
        ...

    def predict(self, x: dict[Feature, float]) -> Label:
        ...


class IrisClassifier:
    def __init__(self, data: Sequence[tuple[Measurements, str]]) -> None:
        ...

    def classify(self, instance: Measurements) -> str:
        ...


class DigitClassifier:
    def __init__(self, data: Sequence[tuple[Pixels, int]]) -> None:
        ...

    def classify(self, instance: Pixels) -> int:
        ...


class BiasClassifier:
    def __init__(self, data: Sequence[tuple[float, bool]]) -> None:
        ...

    def classify(self, instance: float) -> bool:
        ...


class MysteryClassifier1:
    def __init__(self, data: Sequence[tuple[Point2D, bool]]) -> None:
        ...

    def classify(self, instance: Point2D) -> bool:
        ...


class MysteryClassifier2:
    def __init__(self, data: Sequence[tuple[Point3D, bool]]) -> None:
        ...

    def classify(self, instance: Point3D) -> bool:
        ...
