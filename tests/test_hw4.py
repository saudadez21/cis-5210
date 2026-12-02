from homeworks.homework4.homework4 import DominoesGame, create_dominoes_game


def test_board_setup() -> None:
    empty = [[False, False], [False, False]]
    for board in (empty, [[True, False], [True, False]]):
        game = DominoesGame([row[:] for row in board])
        assert game.get_board() == board
        game.reset()
        assert game.get_board() == empty
    for cols in (2, 3):
        game = create_dominoes_game(2, cols)
        assert game.get_board() == [[False] * cols] * 2


def test_legal_moves() -> None:
    empty = create_dominoes_game(3, 3)
    assert empty.is_legal_move(0, 0, True)
    assert empty.is_legal_move(0, 0, False)
    assert list(empty.legal_moves(True)) == [
        (r, c) for r in range(2) for c in range(3)
    ]
    assert list(empty.legal_moves(False)) == [
        (r, c) for r in range(3) for c in range(2)
    ]
    half = DominoesGame([[True, False], [True, False]])
    assert half.is_legal_move(0, 1, True)
    assert list(half.legal_moves(True)) == [(0, 1)]
    assert list(half.legal_moves(False)) == []
    game = DominoesGame([[True, False, False], [True, False, False]])
    assert list(game.legal_moves(True)) == [(0, 1), (0, 2)]
    assert list(game.legal_moves(False)) == [(0, 1), (1, 1)]
    assert not game.is_legal_move(0, 0, False), "Occupied square"
    assert not game.is_legal_move(1, 1, True), "Beyond the bottom edge"
    assert not game.is_legal_move(0, 2, False), "Beyond the right edge"
    assert not game.is_legal_move(-1, 1, True), "Negative row"


def test_placement_and_game_over() -> None:
    game = create_dominoes_game(2, 2)
    assert not game.game_over(True)
    assert not game.game_over(False)
    game.perform_move(0, 0, True)
    assert game.get_board() == [[True, False], [True, False]]
    assert not game.game_over(True)
    assert game.game_over(False)
    game.reset()
    game.perform_move(1, 0, False)
    assert game.get_board() == [[False, False], [True, True]]
    game = create_dominoes_game(3, 3)
    game.perform_move(0, 1, True)
    assert game.get_board() == [
        [False, True, False],
        [False, True, False],
        [False, False, False],
    ]
    game = create_dominoes_game(3, 3)
    game.perform_move(1, 0, False)
    assert game.get_board() == [
        [False, False, False],
        [True, True, False],
        [False, False, False],
    ]


def test_copy_and_successors() -> None:
    board = create_dominoes_game(4, 4)
    copy = board.copy()
    assert copy.get_board() == board.get_board()
    board.perform_move(0, 0, True)
    assert copy.get_board() == [[False] * 4] * 4

    game = create_dominoes_game(2, 2)
    copied = game.copy()
    children = list(game.successors(True))
    assert [move for move, _ in children] == [(0, 0), (0, 1)]
    assert children[0][1].get_board() == [[True, False], [True, False]]
    assert children[1][1].get_board() == [[False, True], [False, True]]
    game.perform_move(0, 0, False)
    assert copied.get_board() == [[False, False], [False, False]]
    children[0][1].reset()
    assert children[1][1].get_board() == [[False, True], [False, True]]
    game = DominoesGame([[True, False], [True, False]])
    outcomes = [
        (move, child.get_board()) for move, child in game.successors(True)
    ]
    assert outcomes == [((0, 1), [[True, True], [True, True]])]


def test_alpha_beta_examples() -> None:
    game = create_dominoes_game(3, 3)
    assert game.get_best_move(True, 1) == ((0, 1), 2, 6)
    assert game.get_best_move(True, 2) == ((0, 1), 3, 10)
    assert game.get_board() == [[False] * 3] * 3, "Search changed the board"
    game.perform_move(0, 1, True)
    assert game.get_best_move(False, 1) == ((2, 0), -3, 2)
    assert game.get_best_move(False, 2) == ((2, 0), -2, 5)
