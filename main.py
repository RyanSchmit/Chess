from turtle import done, numinput, title
import gui
from gui import create_board, place_pieces

def main():
    create_board()
    level = numinput("Difficulty", "Choose AI level (0 = random, 1-5):", default=3, minval=0, maxval=5)
    gui.AI_LEVEL = int(level) if level is not None else 3
    title("Python Chess - Random AI" if gui.AI_LEVEL == 0 else f"Python Chess - Level {gui.AI_LEVEL}")
    place_pieces()
    done()

if __name__ == "__main__":
    main()
