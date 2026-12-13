"""Chess move rules.

Squares are (col, row) tuples with (0, 0) being a8 and (7, 7) being h1.
Pieces are strings like "wP" or "bK": colour followed by piece letter.
"""

KNIGHT_STEPS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
KING_STEPS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
ROOK_DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
BISHOP_DIRS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

# Moving from or capturing on these squares removes the listed castling rights
CASTLING_SQUARES = {
    (4, 7): {"wK", "wQ"}, (7, 7): {"wK"}, (0, 7): {"wQ"},
    (4, 0): {"bK", "bQ"}, (7, 0): {"bK"}, (0, 0): {"bQ"},
}


def on_board(col, row):
    return 0 <= col < 8 and 0 <= row < 8


def opponent(color):
    return "b" if color == "w" else "w"


def forward(color):
    # White moves up the screen, towards row 0
    return -1 if color == "w" else 1


def is_attacked(board, square, by):
    col, row = square

    pawn_row = row - forward(by)
    for dc in (-1, 1):
        if board.get((col + dc, pawn_row)) == by + "P":
            return True

    for dc, dr in KNIGHT_STEPS:
        if board.get((col + dc, row + dr)) == by + "N":
            return True

    for dc, dr in KING_STEPS:
        if board.get((col + dc, row + dr)) == by + "K":
            return True

    for dirs, kinds in ((ROOK_DIRS, "RQ"), (BISHOP_DIRS, "BQ")):
        for dc, dr in dirs:
            c, r = col + dc, row + dr
            while on_board(c, r):
                other = board.get((c, r))
                if other is not None:
                    if other[0] == by and other[1] in kinds:
                        return True
                    break
                c, r = c + dc, r + dr

    return False


def in_check(board, color):
    for square, piece in board.items():
        if piece == color + "K":
            return is_attacked(board, square, opponent(color))
    return False


class Game:
    def __init__(self):
        self.board = {}
        self.turn = "w"
        self.castling = {"wK", "wQ", "bK", "bQ"}
        self.en_passant = None  # square a pawn skipped over on the last move

    def copy(self):
        g = Game()
        g.board = dict(self.board)
        g.turn = self.turn
        g.castling = set(self.castling)
        g.en_passant = self.en_passant
        return g

    def all_moves(self):
        """Every legal (frm, to) move for the side to move."""
        return [(frm, to)
                for frm in list(self.board)
                for to in self.legal_moves(frm)]

    def legal_moves(self, square):
        piece = self.board.get(square)
        if piece is None or piece[0] != self.turn:
            return []
        return [to for to in self._pseudo_moves(square)
                if not self._leaves_king_in_check(square, to)]

    def move(self, frm, to):
        """Play a legal move.

        Returns (captured_square, rook_move, promotion): the square of any
        captured piece, the rook's (from, to) when castling, and the new
        piece code when a pawn promotes.
        """
        piece = self.board.pop(frm)
        color, kind = piece
        captured = to if to in self.board else None
        rook_move = None
        promotion = None

        if kind == "P" and to == self.en_passant:
            captured = (to[0], frm[1])
            del self.board[captured]

        if kind == "K" and abs(to[0] - frm[0]) == 2:
            row = frm[1]
            rook_move = ((7, row), (5, row)) if to[0] == 6 else ((0, row), (3, row))
            self.board[rook_move[1]] = self.board.pop(rook_move[0])

        if kind == "P" and to[1] in (0, 7):
            piece = promotion = color + "Q"

        self.board[to] = piece

        if kind == "P" and abs(to[1] - frm[1]) == 2:
            self.en_passant = (frm[0], (frm[1] + to[1]) // 2)
        else:
            self.en_passant = None

        for square in (frm, to):
            self.castling -= CASTLING_SQUARES.get(square, set())

        self.turn = opponent(color)
        return captured, rook_move, promotion

    def status(self):
        """None while the game is on, otherwise "checkmate" or "stalemate"."""
        if self.all_moves():
            return None
        return "checkmate" if in_check(self.board, self.turn) else "stalemate"

    def _pseudo_moves(self, square):
        """Moves that follow the piece's movement rules, ignoring check."""
        color, kind = self.board[square]
        col, row = square
        moves = []

        if kind == "P":
            d = forward(color)
            one = (col, row + d)
            if on_board(*one) and one not in self.board:
                moves.append(one)
                two = (col, row + 2 * d)
                start_row = 6 if color == "w" else 1
                if row == start_row and two not in self.board:
                    moves.append(two)
            for dc in (-1, 1):
                target = (col + dc, row + d)
                if not on_board(*target):
                    continue
                other = self.board.get(target)
                if (other is not None and other[0] != color) or target == self.en_passant:
                    moves.append(target)

        elif kind in "NK":
            for dc, dr in KNIGHT_STEPS if kind == "N" else KING_STEPS:
                target = (col + dc, row + dr)
                if on_board(*target):
                    other = self.board.get(target)
                    if other is None or other[0] != color:
                        moves.append(target)
            if kind == "K":
                moves += self._castling_moves(color)

        else:
            dirs = {"R": ROOK_DIRS, "B": BISHOP_DIRS, "Q": ROOK_DIRS + BISHOP_DIRS}[kind]
            for dc, dr in dirs:
                c, r = col + dc, row + dr
                while on_board(c, r):
                    other = self.board.get((c, r))
                    if other is None:
                        moves.append((c, r))
                    else:
                        if other[0] != color:
                            moves.append((c, r))
                        break
                    c, r = c + dc, r + dr

        return moves

    def _castling_moves(self, color):
        row = 7 if color == "w" else 0
        enemy = opponent(color)
        if self.board.get((4, row)) != color + "K" or is_attacked(self.board, (4, row), enemy):
            return []

        moves = []
        # (side, rook column, squares that must be empty, squares the king crosses)
        for side, rook_col, empty, path in (("K", 7, (5, 6), (5, 6)),
                                            ("Q", 0, (1, 2, 3), (3, 2))):
            if color + side not in self.castling:
                continue
            if self.board.get((rook_col, row)) != color + "R":
                continue
            if any((c, row) in self.board for c in empty):
                continue
            if any(is_attacked(self.board, (c, row), enemy) for c in path):
                continue
            moves.append((6 if side == "K" else 2, row))
        return moves

    def _leaves_king_in_check(self, frm, to):
        board = dict(self.board)
        piece = board.pop(frm)
        if piece[1] == "P" and to == self.en_passant:
            board.pop((to[0], frm[1]), None)
        board[to] = piece
        return in_check(board, piece[0])
