import random

from rules import in_check

PIECE_VALUES = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 0}

# Piece-square tables from White's point of view, indexed [row][col] with
# row 0 being rank 8. Black pieces look them up with the row flipped.
PST = {
    "P": [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [50, 50, 50, 50, 50, 50, 50, 50],
        [10, 10, 20, 30, 30, 20, 10, 10],
        [5, 5, 10, 25, 25, 10, 5, 5],
        [0, 0, 0, 20, 20, 0, 0, 0],
        [5, -5, -10, 0, 0, -10, -5, 5],
        [5, 10, 10, -20, -20, 10, 10, 5],
        [0, 0, 0, 0, 0, 0, 0, 0],
    ],
    "N": [
        [-50, -40, -30, -30, -30, -30, -40, -50],
        [-40, -20, 0, 0, 0, 0, -20, -40],
        [-30, 0, 10, 15, 15, 10, 0, -30],
        [-30, 5, 15, 20, 20, 15, 5, -30],
        [-30, 0, 15, 20, 20, 15, 0, -30],
        [-30, 5, 10, 15, 15, 10, 5, -30],
        [-40, -20, 0, 5, 5, 0, -20, -40],
        [-50, -40, -30, -30, -30, -30, -40, -50],
    ],
    "B": [
        [-20, -10, -10, -10, -10, -10, -10, -20],
        [-10, 0, 0, 0, 0, 0, 0, -10],
        [-10, 0, 5, 10, 10, 5, 0, -10],
        [-10, 5, 5, 10, 10, 5, 5, -10],
        [-10, 0, 10, 10, 10, 10, 0, -10],
        [-10, 10, 10, 10, 10, 10, 10, -10],
        [-10, 5, 0, 0, 0, 0, 5, -10],
        [-20, -10, -10, -10, -10, -10, -10, -20],
    ],
    "R": [
        [0, 0, 0, 0, 0, 0, 0, 0],
        [5, 10, 10, 10, 10, 10, 10, 5],
        [-5, 0, 0, 0, 0, 0, 0, -5],
        [-5, 0, 0, 0, 0, 0, 0, -5],
        [-5, 0, 0, 0, 0, 0, 0, -5],
        [-5, 0, 0, 0, 0, 0, 0, -5],
        [-5, 0, 0, 0, 0, 0, 0, -5],
        [0, 0, 0, 5, 5, 0, 0, 0],
    ],
    "Q": [
        [-20, -10, -10, -5, -5, -10, -10, -20],
        [-10, 0, 0, 0, 0, 0, 0, -10],
        [-10, 0, 5, 5, 5, 5, 0, -10],
        [-5, 0, 5, 5, 5, 5, 0, -5],
        [0, 0, 5, 5, 5, 5, 0, -5],
        [-10, 5, 5, 5, 5, 5, 0, -10],
        [-10, 0, 5, 0, 0, 0, 0, -10],
        [-20, -10, -10, -5, -5, -10, -10, -20],
    ],
    "K": [
        [-30, -40, -40, -50, -50, -40, -40, -30],
        [-30, -40, -40, -50, -50, -40, -40, -30],
        [-30, -40, -40, -50, -50, -40, -40, -30],
        [-30, -40, -40, -50, -50, -40, -40, -30],
        [-20, -30, -30, -40, -40, -30, -30, -20],
        [-10, -20, -20, -20, -20, -20, -20, -10],
        [20, 20, 0, 0, 0, 0, 20, 20],
        [20, 30, 10, 0, 0, 10, 30, 20],
    ],
}

MATE = 100000
INF = 10 ** 9

LEVELS = {
    0: dict(depth=1, blunder=1.0, quiesce=False),   # always random
    1: dict(depth=1, blunder=0.5, quiesce=False),   # often random
    2: dict(depth=1, blunder=0.15, quiesce=False),  # grabs free material
    3: dict(depth=2, blunder=0.05, quiesce=False),
    4: dict(depth=3, blunder=0.0, quiesce=False),
    5: dict(depth=3, blunder=0.0, quiesce=True),
}

# Root moves scoring within this many centipawns of the best are picked at random
TIE_MARGIN = 10


def random_move(game):
    """Pick a uniformly random legal move for the side to move, or None."""
    moves = game.all_moves()
    return random.choice(moves) if moves else None


def evaluate(game):
    """Material plus piece-square score, from the side to move's point of view."""
    score = 0
    for (col, row), piece in game.board.items():
        color, kind = piece
        table_row = row if color == "w" else 7 - row
        value = PIECE_VALUES[kind] + PST[kind][table_row][col]
        score += value if color == "w" else -value
    return score if game.turn == "w" else -score


def is_capture(game, frm, to):
    return to in game.board or (game.board[frm][1] == "P" and to == game.en_passant)


def order_moves(game, moves):
    """Captures first, most valuable victim / least valuable attacker first."""
    def key(move):
        frm, to = move
        victim = game.board.get(to)
        if victim is None:
            return 0
        return 10 * PIECE_VALUES[victim[1]] - PIECE_VALUES[game.board[frm][1]] + 1
    return sorted(moves, key=key, reverse=True)


def play(game, move):
    child = game.copy()
    child.move(*move)
    return child


def quiesce(game, alpha, beta):
    stand_pat = evaluate(game)
    if stand_pat >= beta:
        return stand_pat
    alpha = max(alpha, stand_pat)

    captures = [m for m in game.all_moves() if is_capture(game, *m)]
    for move in order_moves(game, captures):
        score = -quiesce(play(game, move), -beta, -alpha)
        if score >= beta:
            return score
        alpha = max(alpha, score)
    return alpha


def negamax(game, depth, alpha, beta, ply, use_quiesce):
    if depth == 0:
        return quiesce(game, alpha, beta) if use_quiesce else evaluate(game)

    moves = game.all_moves()
    if not moves:
        return -(MATE - ply) if in_check(game.board, game.turn) else 0

    best = -INF
    for move in order_moves(game, moves):
        score = -negamax(play(game, move), depth - 1, -beta, -alpha, ply + 1, use_quiesce)
        best = max(best, score)
        alpha = max(alpha, score)
        if alpha >= beta:
            break
    return best


def best_move(game, level):
    """Choose a move for the side to move at the given skill level (0-5), or None."""
    settings = LEVELS[level]
    moves = game.all_moves()
    if not moves:
        return None
    if random.random() < settings["blunder"]:
        return random.choice(moves)

    best = -INF
    scored = []
    for move in order_moves(game, moves):
        # Only moves that can land within TIE_MARGIN of the best need exact scores
        alpha = best - TIE_MARGIN if best > -INF else -INF
        score = -negamax(play(game, move), settings["depth"] - 1, -INF, -alpha, 1,
                         settings["quiesce"])
        scored.append((score, move))
        best = max(best, score)

    candidates = [move for score, move in scored if score > best - TIE_MARGIN]
    return random.choice(candidates)
