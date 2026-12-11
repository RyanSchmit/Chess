from turtle import *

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


def get_location(x, y):
    start_x = -320
    start_y = 320
    square_size = 80

    col = ord(x.lower()) - ord("a")  # "a" -> 0 ... "h" -> 7
    row = 8 - y                      # rank 8 is the top row, rank 1 the bottom

    screen_x = start_x + col * square_size + square_size / 2
    screen_y = start_y - row * square_size - square_size / 2
    return screen_x, screen_y

def place_piece(piece, x, y):
    shape(f"./pieces/{piece}.gif")
    penup()
    goto(get_location(x, y))
    stamp()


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

    update()
    done()