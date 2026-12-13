from turtle import *
from rules import Game, in_check
from ai import best_move
from sounds import play

AI_COLOR = "b"
AI_LEVEL = 3

def create_board():
    title("Python Chess")
    screen = Screen()
    screen_size = 1280
    screen.setup(screen_size, screen_size)
    screen.bgcolor("lightblue")
    screen.tracer(0)
    hideturtle()

    def square(color, size):
        pendown()
        pencolor(color)
        fillcolor(color)
        begin_fill()
        for i in range(4):
            forward(size)
            right(90)
        
        end_fill()
        penup()
        forward(size)

    start_x = -320
    start_y = 320
    square_size = 80

    penup()
    goto(start_x, start_y)

    for row in range(8):
        for col in range(8):
            x = start_x + (col * square_size)
            y = start_y - (row * square_size)
            goto(x, y)
            if (col + row) % 2 == 0:
                square("orange", square_size)
            else:
                square("blue", square_size)


START_X = -320
START_Y = 320
SQUARE_SIZE = 80

# (col, row) -> piece turtle, with (0, 0) being a8
occupied = {}
game = Game()
status_writer = None
highlight_writer = None


def show_status(message=None):
    global status_writer
    if status_writer is None:
        status_writer = Turtle(visible=False)
        status_writer.penup()
        status_writer.goto(0, START_Y + 20)

    if message is None:
        player = "White" if game.turn == "w" else "Black"
        message = f"{player} to move"
        if in_check(game.board, game.turn):
            message += " - Check!"

    status_writer.clear()
    status_writer.write(message, align="center", font=("Arial", 28, "bold"))


def show_last_move(frm, to):
    global highlight_writer
    if highlight_writer is None:
        highlight_writer = Turtle(visible=False)
        highlight_writer.penup()

    highlight_writer.clear()
    for (col, row), color in ((frm, "gold"), (to, "yellow")):
        highlight_writer.goto(START_X + col * SQUARE_SIZE, START_Y - row * SQUARE_SIZE)
        highlight_writer.setheading(0)
        highlight_writer.color(color)
        highlight_writer.begin_fill()
        for _ in range(4):
            highlight_writer.forward(SQUARE_SIZE)
            highlight_writer.right(90)
        highlight_writer.end_fill()

    # Fills drawn later sit on top of the canvas, so lift the pieces back above them
    canvas = Screen().getcanvas()
    for piece in occupied.values():
        canvas.tag_raise(piece.turtle._item)


def square_center(col, row):
    screen_x = START_X + col * SQUARE_SIZE + SQUARE_SIZE / 2
    screen_y = START_Y - row * SQUARE_SIZE - SQUARE_SIZE / 2
    return screen_x, screen_y


def square_at(screen_x, screen_y):
    col = int((screen_x - START_X) // SQUARE_SIZE)
    row = int((START_Y - screen_y) // SQUARE_SIZE)
    if 0 <= col < 8 and 0 <= row < 8:
        return col, row
    return None


def get_location(x, y):
    col = ord(x.lower()) - ord("a")  # "a" -> 0 ... "h" -> 7
    row = 8 - y                      # rank 8 is the top row, rank 1 the bottom
    return square_center(col, row)


def place_piece(piece, x, y):
    t = Turtle(shape=f"./pieces/{piece}.gif")
    t.penup()
    t.goto(get_location(x, y))
    t.color_code = piece[0]
    t.square = square_at(*t.position())
    occupied[t.square] = t
    game.board[t.square] = piece

    def on_press(px, py):
        # Bring the piece above the others so it isn't hidden while dragged
        Screen().getcanvas().tag_raise(t.turtle._item)

    def on_drag(px, py):
        # Unbind while moving so queued motion events don't pile up
        t.ondrag(None)
        t.goto(px, py)
        update()
        t.ondrag(on_drag)

    def on_release(px, py):
        target = square_at(px, py)
        if target not in game.legal_moves(t.square):
            t.goto(square_center(*t.square))
            update()
            return

        apply_move(t.square, target)

    if piece[0] != AI_COLOR:
        t.onclick(on_press)
        t.ondrag(on_drag)
        t.onrelease(on_release)


def apply_move(frm, to):
    t = occupied[frm]
    captured, rook_move, promotion = game.move(frm, to)
    play("capture" if captured is not None else "move")
    if captured is not None:
        occupied.pop(captured).hideturtle()

    del occupied[frm]
    t.square = to
    occupied[to] = t
    t.goto(square_center(*to))

    if rook_move is not None:
        rook = occupied.pop(rook_move[0])
        rook.square = rook_move[1]
        occupied[rook.square] = rook
        rook.goto(square_center(*rook.square))

    if promotion is not None:
        t.shape(f"./pieces/{promotion}.gif")

    show_last_move(frm, to)

    status = game.status()
    if status == "checkmate":
        winner = "Black" if game.turn == "w" else "White"
        title(f"Python Chess - Checkmate, {winner} wins")
        show_status(f"Checkmate - {winner} wins!")
    elif status == "stalemate":
        title("Python Chess - Stalemate")
        show_status("Stalemate - Draw")
    else:
        show_status()
        if game.turn == AI_COLOR:
            Screen().ontimer(ai_turn, 500)
    update()


def ai_turn():
    show_status("Black is thinking...")
    update()
    move = best_move(game, AI_LEVEL)
    if move is not None:
        apply_move(*move)


def place_pieces():
    back_rank = "RNBQKBNR"

    # Register each image only once: re-registering replaces the image,
    # which erases every piece already stamped with the old one.
    screen = Screen()
    for color in "wb":
        for letter in "PRNBQK":
            screen.register_shape(f"./pieces/{color}{letter}.gif")

    for color, pawn_rank, back_rank_y in (("w", 2, 1), ("b", 7, 8)):
        # Pawns
        for x in "abcdefgh":
            place_piece(color + "P", x, pawn_rank)

        # Rooks, knights, bishops, queen, king
        for x, letter in zip("abcdefgh", back_rank):
            place_piece(color + letter, x, back_rank_y)

    show_status()
    update()