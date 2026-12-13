from turtle import done, numinput, title
import gui
from gui import create_board, place_pieces

def main():
    create_board()
    level = numinput("Difficulty", "Choose AI level (1-5):", default=3, minval=1, maxval=5)
    gui.AI_LEVEL = int(level) if level is not None else 3
    title(f"Python Chess - Level {gui.AI_LEVEL}")
    place_pieces()
    done()

if __name__ == "__main__":
    main()
