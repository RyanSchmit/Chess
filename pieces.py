from PIL import Image, ImageDraw
import os

SIZE = 60          # pixel size of each piece; match this to your board square size
OUT_DIR = "pieces"
KEY = (255, 0, 255)  # background colour that becomes transparent

STYLES = {
    "w": dict(fill=(245, 245, 235), line=(20, 20, 20),    detail=(20, 20, 20)),
    "b": dict(fill=(45, 45, 45),    line=(170, 170, 170), detail=(230, 230, 230)),
}

# Shapes are drawn on a 100x100 grid and scaled to SIZE
s = SIZE / 100
def P(pts): return [(x * s, y * s) for x, y in pts]
def B(box): return [v * s for v in box]
W = max(1, round(2 * s))  # outline width

def poly(d, st, pts): d.polygon(P(pts), fill=st["fill"], outline=st["line"], width=W)
def oval(d, st, box): d.ellipse(B(box), fill=st["fill"], outline=st["line"], width=W)

def base(d, st):
    poly(d, st, [(22, 92), (78, 92), (74, 82), (26, 82)])

def pawn(d, st):
    base(d, st)
    poly(d, st, [(38, 82), (62, 82), (56, 52), (44, 52)])
    oval(d, st, (34, 46, 66, 56))
    oval(d, st, (37, 18, 63, 44))

def rook(d, st):
    base(d, st)
    poly(d, st, [(32, 82), (68, 82), (64, 40), (36, 40)])
    poly(d, st, [(28, 42), (28, 16), (37, 16), (37, 24), (45, 24), (45, 16),
                 (55, 16), (55, 24), (63, 24), (63, 16), (72, 16), (72, 42)])

def knight(d, st):
    base(d, st)
    poly(d, st, [(30, 82), (74, 82), (72, 62), (70, 44), (66, 30), (58, 20),
                 (54, 8), (50, 18), (42, 18), (30, 26), (20, 38), (14, 50),
                 (18, 58), (26, 58), (36, 52), (44, 50), (46, 56), (34, 70)])
    d.ellipse(B((38, 27, 45, 34)), fill=st["detail"])   # eye
    d.ellipse(B((18, 47, 22, 51)), fill=st["detail"])   # nostril

def bishop(d, st):
    base(d, st)
    poly(d, st, [(40, 82), (60, 82), (56, 52), (44, 52)])
    oval(d, st, (45, 5, 55, 15))      # top ball
    oval(d, st, (35, 14, 65, 50))     # mitre
    d.line(P([(55, 22), (46, 36)]), fill=st["detail"], width=W)  # slit
    oval(d, st, (32, 46, 68, 56))     # collar

def queen(d, st):
    base(d, st)
    poly(d, st, [(34, 82), (66, 82), (60, 50), (40, 50)])
    peaks = [(22, 22), (38, 14), (50, 10), (62, 14), (78, 22)]
    poly(d, st, [(30, 50), (22, 22), (36, 38), (38, 14), (46, 34), (50, 10),
                 (54, 34), (62, 14), (64, 38), (78, 22), (70, 50)])
    for x, y in peaks:
        oval(d, st, (x - 4, y - 4, x + 4, y + 4))
    oval(d, st, (30, 44, 70, 54))

def king(d, st):
    base(d, st)
    poly(d, st, [(34, 82), (66, 82), (60, 50), (40, 50)])
    poly(d, st, [(46, 4), (54, 4), (54, 10), (62, 10), (62, 18), (54, 18),
                 (54, 28), (46, 28), (46, 18), (38, 18), (38, 10), (46, 10)])
    poly(d, st, [(30, 50), (26, 30), (40, 34), (50, 24), (60, 34), (74, 30), (70, 50)])
    oval(d, st, (30, 44, 70, 54))

PIECES = {"K": king, "Q": queen, "R": rook, "B": bishop, "N": knight, "P": pawn}

def save_transparent_gif(img, path):
    pal = img.convert("P", palette=Image.ADAPTIVE)
    key_index = pal.getpixel((0, 0))           # the corner is always background
    pal.save(path, transparency=key_index)

if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    for color, st in STYLES.items():
        for letter, draw_fn in PIECES.items():
            img = Image.new("RGB", (SIZE, SIZE), KEY)
            draw_fn(ImageDraw.Draw(img), st)
            path = os.path.join(OUT_DIR, f"{color}{letter}.gif")
            save_transparent_gif(img, path)
            print("saved", path)