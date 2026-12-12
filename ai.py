import random


def random_move(game):
    """Pick a uniformly random legal move for the side to move, or None."""
    moves = [(frm, to)
             for frm in list(game.board)
             for to in game.legal_moves(frm)]
    return random.choice(moves) if moves else None
