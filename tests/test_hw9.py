from homeworks.homework9 import homework9_data as data
from homeworks.homework9.homework9 import (
    BiasClassifier,
    BinaryPerceptron,
    DigitClassifier,
    IrisClassifier,
    MulticlassPerceptron,
    MysteryClassifier1,
    MysteryClassifier2,
)


def test_binary_example() -> None:
    training: list[tuple[dict[str, float], bool]] = [
        ({"x1": 1}, True),
        ({"x2": 1}, True),
        ({"x1": -1}, False),
        ({"x2": -1}, False),
    ]
    model = BinaryPerceptron(training, 1)
    examples: list[dict[str, float]] = [
        {"x1": 1},
        {"x1": 1, "x2": 1},
        {"x1": -1, "x2": 1.5},
        {"x1": -0.5, "x2": -2},
        {},
        {"unseen": 10},
        {"x1": 1, "x2": -1},
    ]
    assert [model.predict(x) for x in examples] == [
        True,
        True,
        True,
        False,
        False,
        False,
        False,
    ]


def test_binary_multiple_passes() -> None:
    positive: dict[str, float] = {"x1": 1, "x2": 1}
    negative: dict[str, float] = {"x1": 2}
    examples = [(positive, True), (negative, False)]
    assert BinaryPerceptron(examples, 1).predict(positive) is False
    trained = BinaryPerceptron(examples, 2)
    assert trained.predict(positive) is True
    assert trained.predict(negative) is False


def test_multiclass_example() -> None:
    points = [
        (1, 0),
        (1, 1),
        (0, 1),
        (-1, 1),
        (-1, 0),
        (-1, -1),
        (0, -1),
        (1, -1),
    ]
    examples: list[tuple[dict[str, float], int]] = [
        ({key: val for key, val in (("x1", x), ("x2", y)) if val}, index)
        for index, (x, y) in enumerate(points, 1)
    ]
    numbers = MulticlassPerceptron(examples, 10)
    assert [numbers.predict(x) for x, _ in examples] == list(range(1, 9))

    labels = [
        "east",
        "northeast",
        "north",
        "northwest",
        "west",
        "southwest",
        "south",
        "southeast",
    ]
    training: list[tuple[dict[str, float], tuple[str]]] = [
        ({"x1": x, "x2": y}, (label,))
        for (x, y), label in zip(points, labels, strict=True)
    ]
    model = MulticlassPerceptron(training, 10)
    assert [model.predict(x) for x, _ in training] == [
        (label,) for label in labels
    ]


def test_iris_example() -> None:
    model = IrisClassifier(data.iris)
    assert model.classify((5.1, 3.5, 1.4, 0.2)) == "iris-setosa"
    assert model.classify((7.0, 3.2, 4.7, 1.4)) == "iris-versicolor"


def test_digit_example() -> None:
    # fmt: off
    zero = (
        0, 0, 5, 13, 9, 1, 0, 0,
        0, 0, 13, 15, 10, 15, 5, 0,
        0, 3, 15, 2, 0, 11, 8, 0,
        0, 4, 12, 0, 0, 8, 8, 0,
        0, 5, 8, 0, 0, 9, 8, 0,
        0, 4, 11, 0, 1, 12, 7, 0,
        0, 2, 14, 5, 10, 12, 0, 0,
        0, 0, 6, 13, 10, 0, 0, 0,
    )
    # fmt: on
    assert DigitClassifier(data.digits).classify(zero) == 0


def test_bias_example() -> None:
    model = BiasClassifier(data.bias)
    assert [model.classify(x) for x in (-1, 0, 0.5, 1.5, 2)] == [
        False,
        False,
        False,
        True,
        True,
    ]


def test_mystery_2d_example() -> None:
    model = MysteryClassifier1(data.mystery1)
    inputs = [(0, 0), (0, 1), (-1, 0), (1, 2), (-3, -4)]
    expected = [False, False, False, True, True]
    assert [model.classify(x) for x in inputs] == expected


def test_mystery_3d_example() -> None:
    model = MysteryClassifier2(data.mystery2)
    inputs = [(1, 1, 1), (-1, -1, -1), (1, 2, -3), (-1, -2, 3)]
    assert [model.classify(x) for x in inputs] == [True, False, False, True]
