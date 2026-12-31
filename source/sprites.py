"""Pixel Jason: draws every sprite strip, GIF, the CSS, the manifest and the favicons.

Run: python3 sprites.py
Output: static/sprites/ (strips, sprites.css, sprites.json, gif/, preview.png) and static/img/ (favicons).

One frame is 40 x 40 pixels. The character is drawn from parts (legs, body, arms, head, props),
so a new action is one new function that returns a list of frames.
"""
import json
from pathlib import Path
from PIL import Image

W = H = 40
ROOT = Path(__file__).parent
OUT = ROOT / "static" / "sprites"
IMG = ROOT / "static" / "img"

PAL = {
    "H": (27, 27, 34), "h": (66, 66, 84),            # hair, hair highlight
    "S": (229, 172, 128), "s": (201, 140, 98),       # skin, skin shade
    "E": (30, 24, 28), "W": (255, 255, 255), "B": (238, 132, 118), "M": (150, 58, 58),
    "J": (31, 40, 68), "j": (52, 64, 104), "C": (22, 28, 48), "A": (42, 54, 92),   # jacket
    "P": (163, 170, 142), "p": (133, 140, 114), "F": (246, 246, 240),             # trousers, shoes
    "T": (22, 160, 150), "t": (126, 224, 208),       # teal props
    "G": (104, 114, 128), "g": (196, 204, 214), "L": (176, 226, 244), "l": (232, 248, 255),
    "N": (122, 86, 58), "Y": (246, 196, 66), "R": (226, 72, 84), "r": (250, 150, 160),
    "V": (150, 130, 240), "O": (244, 140, 66), "D": (18, 18, 26), "X": (250, 250, 250), "x": (212, 218, 228),
}
OUTLINE = {"": (20, 20, 28, 255), "-dark": (236, 241, 255, 255)}

HEAD = {
    "front": ["..HHHHHHHH..", ".HHHhhHHHHH.", ".HHHHHHHHHH.", "HHHHHSSHHHHH", "HHHSSSSSSHHH", "HHSSSSSSSSHH",
              "HSSSSSSSSSSH", "HSSSSSSSSSSH", "HSSSSSSSSSSH", "HSSSSSSSSSSH", ".HSSSSSSSSH.", ".HH.ssss.HH."],
    "right": ["..HHHHHHHH..", ".HHHHhhHHHH.", ".HHHHHHHHHH.", "HHHHHHHHSSHH", "HHHHHSSSSSSH", "HHHHSSSSSSSS",
              "HHHHSSSSSSSS", "HHHHSSSSSSSS", "HHHHSSSSSSSS", "HHHHSSSSSSS.", ".HHHHSSSSSS.", ".HHH..sss..."],
}
EYES = {"front": ((3, 6), (8, 6)), "right": ((7, 6), (10, 6))}
BODY = [".JCCCCJ.", "JJJJJJJJ", "JjjjjjjJ", "JJJJJJJJ", "JjjjjjjJ", ".JJJJJJ."]

MAG = [".GGGG....", "GLLLLG...", "GLlLLG...", "GLLLLG...", "GLLLLG...", ".GGGGN...", ".....NN..", "......NN.", ".......N."]
ARROW = ["..TTT..", "..TtT..", "..TTT..", "TTTTTTT", ".TTTTT.", "..TTT..", "...T..."]
ARROW_HIT = [r.replace("T", "t") for r in ARROW]
BOOK = ["XXXXX..XXXXX", "XxxxXTTXxxxX", "XXXXXTTXXXXX", "TTTTTTTTTTTT"]
PLANE = ["......XX", "...XXXXX", "XXXXXXX.", "..xXXX..", "...xX...", "...x...."]
QMARK = [".YYY.", "Y...Y", "....Y", "...Y.", "..Y..", ".....", "..Y.."]
HEART_S = [".R.R.", "RRRRR", ".RRR.", "..R.."]
HEART_B = [".RR.RR.", "RrRRRRR", "RRRRRRR", ".RRRRR.", "..RRR..", "...R..."]
CARD = ["XXXXXXX", "XTTxxxX", "XxxxxxX", "XXXXXXX"]
MUG = ["XXXX.", "XXXXX", "XTTXX", "XXXX."]
LAPTOP = ["gggggggggg", "gggggggggg", "ggggTTgggg", "ggggTTgggg", "gggggggggg", "GGGGGGGGGGGG"]
SHADES = ["DDDDDDDDDD", ".DDD..DDD."]


class Frame:
    """One 40 x 40 frame. px gets an outline; fx (sparks, Zs, confetti) does not."""

    def __init__(self):
        self.px, self.fx = {}, {}

    def put(self, x, y, c):
        if c != "." and 0 <= x < W and 0 <= y < H:
            self.px[(x, y)] = PAL[c]

    def rect(self, x, y, w, h, c):
        for i in range(w):
            for j in range(h):
                self.put(x + i, y + j, c)

    def art(self, rows, x, y):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                self.put(x + i, y + j, c)

    def limb(self, p0, p1, c="A", hand="S"):
        """A 2-pixel-thick arm from shoulder p0 to hand p1."""
        (x0, y0), (x1, y1) = p0, p1
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(n + 1):
            x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
            self.rect(x, y, 2, 2, c)
        self.rect(x1, y1, 2, 2, hand)

    def spark(self, pts, c):
        for x, y in pts:
            if 0 <= x < W and 0 <= y < H:
                self.fx[(x, y)] = PAL[c]

    def image(self, outline):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for (x, y) in self.px:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if q not in self.px and 0 <= q[0] < W and 0 <= q[1] < H:
                    im.putpixel(q, outline)
        for q, c in self.px.items():
            im.putpixel(q, c + (255,))
        for q, c in self.fx.items():
            im.putpixel(q, c + (255,))
        return im


def face(f, hx, hy, side, eyes, mouth):
    (lx, ly), (rx, ry) = EYES[side]
    L, R = (hx + lx, hy + ly), (hx + rx, hy + ry)
    if eyes == "open":
        for x, y in (L, R):
            f.rect(x, y, 1, 2, "E")
    elif eyes == "happy":
        for x, y in (L, R):
            for q in ((x - 1, y + 1), (x, y), (x + 1, y + 1)):
                f.put(*q, "E")
    elif eyes == "closed":
        f.rect(L[0] - 1, L[1] + 1, 2, 1, "E"); f.rect(R[0], R[1] + 1, 2, 1, "E")
    elif eyes == "down":
        for x, y in (L, R):
            f.rect(x, y + 1, 1, 2, "E")
    elif eyes == "up":
        for x, y in (L, R):
            f.rect(x, y - 1, 1, 2, "E")
    elif eyes == "shades":
        f.art(SHADES, hx + 1, hy + 6)
    if side == "front":
        f.put(hx + 2, hy + 8, "B"); f.put(hx + 9, hy + 8, "B")
        mx, mw = hx + 4, 4
    else:
        f.put(hx + 10, hy + 8, "B")
        mx, mw = hx + 8, 3
    if mouth == "smile":
        f.rect(mx, hy + 9, mw, 1, "W")
    elif mouth == "open":
        f.rect(mx, hy + 9, mw, 1, "W"); f.rect(mx + 1, hy + 10, mw - 2, 1, "M")
    elif mouth == "small":
        f.rect(mx + 1, hy + 9, mw - 2, 1, "M")
    elif mouth == "o":
        f.rect(mx + 1, hy + 9, 2, 2, "M")


def jason(x=0, y=0, bob=0, head=(0, 0), side="front", eyes="open", mouth="smile", lh=(14, 31), rh=(24, 31),
          legs=((0, 0), (0, 0)), sit=False, hang=False, props=(), behind=(), fx=()):
    """Draw the character. x, y move everything; bob squashes body and head down; lh and rh are the hands.
    props are (art, x, y) drawn in front, behind are drawn first, fx are (points, colour)."""
    f = Frame()
    by = y + bob
    for art, px_, py_ in behind:
        f.art(art, px_, py_)
    sl, sr = (14 + x, 27 + by), (24 + x, 27 + by)
    hand_l = lh if hang else (lh[0] + x, lh[1] + by)
    hand_r = rh if hang else (rh[0] + x, rh[1] + by)
    if hang:
        f.limb(sl, hand_l); f.limb(sr, hand_r)
    if sit:
        f.rect(13 + x, 34 + y, 14, 2, "P"); f.rect(13 + x, 36 + y, 14, 1, "p")
        f.rect(11 + x, 35 + y, 3, 2, "F"); f.rect(26 + x, 35 + y, 3, 2, "F")
    else:
        for i, (dx, lift) in enumerate(legs):
            lx = (16 if i == 0 else 21) + x + dx
            top, shoe = 33 + by, 36 + y - lift
            f.rect(lx, min(top, shoe - 1), 3, max(shoe - top, 1), "P")
            f.rect(lx, shoe - 1, 3, 1, "p")
            f.rect(lx, shoe, 3 + (1 if side == "right" else 0), 1, "F")
    f.art(BODY, 16 + x, 27 + by)
    hx, hy = 14 + x + head[0], 15 + by + head[1]
    f.art(HEAD[side], hx, hy)
    face(f, hx, hy, side, eyes, mouth)
    if not hang:
        f.limb(sl, hand_l); f.limb(sr, hand_r)
    for art, px_, py_ in props:
        f.art(art, px_, py_)
    for pts, c in fx:
        f.spark(pts, c)
    return f


def chevron(x, y):
    return [(x, y), (x + 1, y + 1), (x + 2, y + 2), (x + 1, y + 3), (x, y + 4)]


def zed(x, y, n=3):
    return [(x + i, y) for i in range(n)] + [(x + n - 1 - i, y + i) for i in range(n)] + [(x + i, y + n - 1) for i in range(n)]


# ---- actions -------------------------------------------------------------------------------------------------
def idle():
    bobs = [0, 0, 0, 1, 1, 1, 0, 0]
    return [jason(bob=b, eyes="closed" if i == 6 else "open") for i, b in enumerate(bobs)]


def run():
    cyc = [(((2, 1), (-2, 0)), 0), (((1, 0), (-1, 1)), -1), (((0, 0), (0, 2)), -1),
           (((-2, 0), (2, 1)), 0), (((-1, 1), (1, 0)), -1), (((0, 2), (0, 0)), -1)]
    arms = [((12, 29), (27, 29)), ((13, 30), (26, 30)), ((14, 31), (24, 31)),
            ((17, 29), (22, 30)), ((15, 30), (23, 31)), ((14, 31), (24, 31))]
    out = []
    for i, ((legs, dy), (lh, rh)) in enumerate(zip(cyc, arms)):
        flap = [(12, 22 + dy + (i % 2)), (11, 23 + dy + (i % 3 == 0))]
        f = jason(y=dy, head=(1, 0), side="right", legs=legs, lh=lh, rh=rh, mouth="open" if i % 3 == 0 else "smile")
        for q in flap:
            f.put(q[0], q[1], "H")
        out.append(f)
    return out


def search():
    out = []
    for i, lx in enumerate([28, 26, 23, 20, 20, 20, 23, 26]):
        over = lx == 20
        f = jason(head=(1 if lx > 22 else 0, 0), eyes="open", mouth="small" if over else "smile",
                  lh=(15, 30), rh=(lx + 6, 27), props=[(MAG, lx, 19)])
        if over:
            f.rect(lx + 2, 21, 2, 2, "E"); f.put(lx + 2, 21, "W")
            if i == 4:
                f.spark([(lx + 7, 17), (lx + 8, 16), (lx + 9, 17), (lx + 8, 18)], "Y")
        out.append(f)
    return out


def jump():
    seq = [(0, 0, 2, "up"), (0, 2, 2, "up"), (-4, 0, 2, "up"), (-6, 0, 0, "happy"), (-5, 0, 0, "happy"),
           (-3, 0, 1, "open"), (0, 2, 2, "happy"), (0, 0, 2, "happy")]
    out = []
    for i, (y, bob, ay, eyes) in enumerate(seq):
        up = y < 0
        hit = i in (3, 4)
        f = jason(y=y, bob=bob, eyes=eyes, mouth="open" if up else "smile",
                  lh=(11, 19) if up else (14, 31 - (bob and 1)), rh=(27, 19) if up else (24, 31 - (bob and 1)),
                  legs=((-1, 1), (1, 1)) if up else ((0, 0), (0, 0)),
                  props=[(ARROW_HIT if hit else ARROW, 17, ay)])
        if hit:
            f.spark([(13, 3), (12, 2), (27, 3), (28, 2), (14, 1), (26, 1)], "Y")
        out.append(f)
    return out


def wave():
    hands = [(24, 31), (27, 22), (28, 19), (26, 18), (28, 19), (26, 18), (28, 19), (27, 24)]
    return [jason(rh=h, eyes="open" if i in (0, 7) else "happy", mouth="smile" if i in (0, 7) else "open",
                  head=(0, 0) if i in (0, 7) else (-1 if i % 2 else 0, 0)) for i, h in enumerate(hands)]


def type_():
    glyph = [[(30, 12), (29, 13), (30, 14)], [(32, 13), (31, 14), (32, 15), (31, 16)], [(33, 12), (34, 13), (33, 14)]]
    out = []
    for i in range(6):
        f = jason(bob=3, sit=True, eyes="down", mouth="small" if i % 3 else "smile",
                  lh=(12, 30 + i % 2), rh=(26, 30 + (i + 1) % 2), props=[(LAPTOP, 15, 30), ([LAPTOP[-1]], 14, 35)])
        for k in range(3):
            if (i + k) % 3 != 2:
                f.spark([(x, y - (i + k) % 3 * 2) for x, y in glyph[k]], "T")
        out.append(f)
    return out


def read():
    out = []
    for i in range(6):
        f = jason(eyes="closed" if i == 5 else "down", mouth="smile" if i in (4, 5) else "small",
                  lh=(12, 29), rh=(26, 29), props=[(BOOK, 14, 28)])
        if i == 2:
            f.rect(20, 25, 1, 3, "X"); f.put(21, 25, "X")
        if i == 3:
            f.rect(18, 26, 2, 2, "X")
        out.append(f)
    return out


def mail():
    spec = [((26, 21), (25, 16), 0, "open"), ((25, 20), (23, 15), -1, "open"), ((28, 24), (30, 17), 1, "happy"),
            ((28, 27), (33, 12), 0, "happy"), ((25, 30), (36, 7), 0, "happy"), ((24, 31), None, 0, "up"),
            ((28, 19), None, 0, "happy"), ((26, 18), None, 0, "happy")]
    out = []
    for i, (rh, plane, hd, eyes) in enumerate(spec):
        f = jason(rh=rh, head=(hd, 0), eyes=eyes, mouth="open" if i in (2, 3, 6, 7) else "smile",
                  props=[(PLANE, plane[0], plane[1])] if plane else [])
        if plane and i >= 2:
            f.spark([(plane[0] - 2, plane[1] + 4), (plane[0] - 4, plane[1] + 5)], "g")
        out.append(f)
    return out


def point():
    out = []
    for i, b in enumerate([0, 1, 2, 1, 0, 0]):
        f = jason(head=(1, 0), side="right", lh=(15, 30), rh=(29 + b, 27), mouth="open" if b else "smile")
        f.spark(chevron(34 + (i % 3), 25), "T")
        if i % 3 != 2:
            f.spark(chevron(31 + (i % 3) + 6, 25), "t")
        out.append(f)
    return out


def think():
    out = []
    for i in range(8):
        b = [0, 0, -1, -1, 0, 0, 1, 1][i]
        f = jason(head=(1 if i < 4 else 0, 0), eyes="up", mouth="small", lh=(20, 30), rh=(22, 25),
                  props=[(QMARK, 30, 3 + b)])
        f.spark([(27, 13), (28, 11 + (i % 2))], "g")
        out.append(f)
    return out


def sleep(hang=False):
    out = []
    for i in range(8):
        kw = dict(eyes="closed", mouth="o" if i % 4 < 2 else "small", head=(0, 1),
                  fx=[(zed(27 + i // 2, 14 - i, 3), "V"), (zed(31, 9 - (i + 3) % 8, 4), "V")])
        out.append(_hang(i, **kw) if hang else jason(bob=1 if i % 4 < 2 else 0, **kw))
    return out


def shades(hang=False):
    out = []
    for i, dy in enumerate([-9, -4, 0, 0, 0, 0, 0, 0]):
        on = dy == 0
        kw = dict(eyes="shades" if on else "up", mouth="smile")
        if not hang:
            kw.update(rh=(27, 24) if i >= 5 else (24, 31))
        f = _hang(i, **kw) if hang else jason(**kw)
        hx = 14 + (0 if not hang else [-1, -1, 0, 1, 1, 1, 0, -1][i])
        if not on:
            f.art(SHADES, hx + 1, 21 + dy)
        elif i in (3, 4, 5):
            sx = hx + 2 + (i - 3) * 3
            f.spark([(sx, 21), (sx + 1, 22)], "W")
        if not hang and i >= 5:
            f.rect(27, 22, 1, 2, "S")
        out.append(f)
    return out


def cheer():
    conf = [(8, 2, "Y"), (13, 9, "R"), (30, 4, "T"), (34, 12, "V"), (5, 15, "O"), (26, 0, "r"), (17, 5, "t"), (36, 20, "Y")]
    out = []
    for i, (y, bob) in enumerate([(0, 1), (-3, 0), (-5, 0), (-3, 0), (0, 1), (-3, 0), (-5, 0), (-3, 0)]):
        f = jason(y=y, bob=bob, eyes="happy", mouth="open",
                  lh=(11, 18) if i % 2 else (12, 16), rh=(27, 18) if i % 2 else (26, 16),
                  legs=((-1, 1), (1, 1)) if y else ((0, 0), (0, 0)))
        for x, y0, c in conf:
            yy = (y0 + i * 4) % 36
            f.spark([(x, yy), (x + (i % 2), yy + 1)], c)
        out.append(f)
    return out


def pulse():
    out = []
    for i in range(8):
        big = i in (1, 3)
        f = jason(eyes="closed" if i in (1, 3) else "open", lh=(19, 29),
                  props=[(HEART_B, 17, 5) if big else (HEART_S, 18, 7)])
        blip = 4 + i * 4
        line = [(x, 10) for x in list(range(4, 16)) + list(range(26, 37)) if abs(x - blip) > 1]
        f.spark(line, "r")
        if blip < 15 or blip > 26:
            f.spark([(blip - 1, 9), (blip, 7), (blip, 8), (blip + 1, 12), (blip + 1, 11)], "R")
        out.append(f)
    return out


def card():
    out = []
    for i in range(6):
        bow = 1 if i in (2, 3) else 0
        f = jason(head=(0, bow), eyes="happy" if bow else "open", rh=(27, 28), props=[(CARD, 28, 24)])
        if i in (1, 4):
            f.spark([(36, 22), (37, 21), (38, 22), (37, 23)], "Y")
        out.append(f)
    return out


def coffee():
    spec = [((25, 29), "open", "smile"), ((25, 29), "open", "smile"), ((23, 26), "open", "small"), ((21, 24), "closed", "small"),
            ((21, 24), "closed", "small"), ((23, 26), "happy", "open"), ((25, 29), "happy", "open"), ((25, 29), "open", "smile")]
    out = []
    for i, (rh, eyes, mouth) in enumerate(spec):
        f = jason(rh=rh, eyes=eyes, mouth=mouth, props=[(MUG, rh[0] - 1, rh[1] - 3)])
        if rh[1] == 29:
            f.spark([(rh[0] + (i % 2), rh[1] - 6), (rh[0] + 1 - (i % 2), rh[1] - 8)], "g")
        out.append(f)
    return out


def _hang(i, **kw):
    sway = [-1, -1, 0, 1, 1, 1, 0, -1][i]
    kw.setdefault("eyes", "closed" if i == 5 else "open")
    return jason(x=sway, hang=True, lh=(12, 14), rh=(26, 14), legs=((-sway, 0), (-sway, 1 if sway else 0)), **kw)


def hang():
    return [_hang(i) for i in range(8)]


def peek():
    eyes = ["open", "open", "open", "closed", "open", "up", "up", "open"]
    return [jason(hang=True, lh=(11, 21), rh=(27, 21), eyes=e) for e in eyes]


CAP = ["......DD......", "....DDDDDD....", "DDDDDDDDDDDDDD", "..DDDDDDDDDD.."]
BOARD = ["NNNNNNNNN", "NXXXXXXXN", "NXTTXXXXN", "NXXXTTXXN", "NXTTTXXXN", "NXXXXXXXN", "NNNNNNNNN"]


def grad():
    """Still pose: graduation cap and a rolled certificate."""
    f = jason(eyes="happy", mouth="open", rh=(26, 26), props=[(CAP, 13, 12), (["XXXXXX", "XRXXXX"], 25, 23)])
    f.rect(26, 15, 1, 5, "Y"); f.rect(25, 19, 3, 2, "Y")
    return [f]


def medal():
    """Still pose: a medal on a ribbon, thumb up."""
    f = jason(eyes="happy", mouth="smile", rh=(27, 24))
    f.rect(27, 22, 1, 2, "S")
    for q in ((17, 27), (18, 28), (22, 27), (21, 28)):
        f.put(q[0], q[1], "R")
    f.rect(19, 29, 2, 1, "R"); f.rect(18, 30, 4, 3, "Y"); f.rect(19, 31, 2, 1, "W")
    return [f]


def teach():
    """Still pose, facing front: a book in one hand, a pointer with a star in the other."""
    f = jason(eyes="happy", mouth="open", lh=(17, 30), rh=(27, 21), props=[(["TTTTT", "TXXXT", "TTTTT"], 14, 29)])
    f.rect(28, 17, 1, 4, "N")
    f.spark([(28, 14), (27, 15), (28, 15), (29, 15), (28, 16)], "Y")
    return [f]


ACTIONS = {  # name: (frames, frames per second, where it is used)
    "idle": (idle, 6, "standing still"), "run": (run, 12, "travel to a button; flip it to run left"),
    "search": (search, 7, "See my work"), "jump": (jump, 10, "downloads"), "wave": (wave, 8, "hello"),
    "type": (type_, 9, "GitHub and code"), "read": (read, 5, "notes and articles"), "mail": (mail, 9, "email"),
    "point": (point, 8, "next and previous; flip it to point left"), "think": (think, 5, "page not found, open questions"),
    "sleep": (sleep, 4, "dark mode"), "shades": (shades, 8, "light mode"), "cheer": (cheer, 10, "a good result"),
    "pulse": (pulse, 8, "heart-rate work"), "card": (card, 6, "LinkedIn and contact"), "coffee": (coffee, 5, "about me"),
    "hang": (hang, 6, "hangs under the navigation bar"),
    "peek": (peek, 5, "looks over the top edge of a card when there is little room"),
    "grad": (grad, 1, "still: grades and degree"), "medal": (medal, 1, "still: awards and honours"), "teach": (teach, 1, "still: teaching"),
    "hang-shades": (lambda: shades(True), 8, "navigation bar, light mode"),
    "hang-sleep": (lambda: sleep(True), 4, "navigation bar, dark mode"),
}


ICONS = {   # small still icons, 16 x 16
    "trophy": ["YYYYYYYYYYYY", "YYYWYYYYYYYY", "Y.YWYYYYYY.Y", "Y.YYYYYYYY.Y", ".YYYYYYYYYY.", "...YYYYYY...", "....YYYY....",
               ".....YY.....", ".....YY.....", "...YYYYYY...", "..NNNNNNNN.."],
    "medal": ["TT........TT", ".TT......TT.", "..TT....TT..", "...TTTTTT...", "...YYYYYY...", "..YYYYYYYY..", "..YYYWWYYY..",
              "..YYYWWYYY..", "..YYYYYYYY..", "...YYYYYY..."],
    "code": ["GGGGGGGGGGGG", "GDDDDDDDDDDG", "GDtDDDDDDDDG", "GDDtDDDDDDDG", "GDtDDttttDDG", "GDDDDDDDDDDG", "GDDDDDDDDDDG", "GGGGGGGGGGGG"],
    "model": ["TT........TT", "TT........TT", "..g......g..", "...g....g...", "....gTTg....", ".....TT.....", "....gTTg....", "...g....g...",
              "..g......g..", "TT........TT", "TT........TT"],
    "agent": [".VVVVVVVVVV.", "VVVVVVVVVVVV", "VVWVVWVVWVVV", "VVVVVVVVVVVV", ".VVVVVVVVVV.", "...VVV......", "..VV........"],
    "data": ["..TTTTTTTT..", ".TttttttttT.", ".TTTTTTTTTT.", ".TTTTTTTTTT.", ".TttttttttT.", ".TTTTTTTTTT.", ".TTTTTTTTTT.", ".TttttttttT.", "..TTTTTTTT.."],
    "speak": ["OOOOOOOO....", "OWWOOWWO....", "OOOOOOOO....", "OOOOOOOOYYYY", "..OO..YYYYYY", "......YWWWWY", "......YYYYYY", ".......YY..."],
    "star": [".....YY.....", ".....YY.....", "....YWYY....", "YYYYYWYYYYYY", ".YYYYYYYYYY.", "..YYYYYYYY..", "..YYYYYYYY..",
             ".YYYY..YYYY.", ".YY......YY."],
}


def icon(name, outline):
    f = Frame()
    rows = ICONS[name]
    f.art(rows, 2, 2 + (12 - len(rows)) // 2)
    return f.image(outline).crop((0, 0, 16, 16))


def favicon(wink=False):
    """16 x 16 head on a mint tile."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    tile = (191, 232, 220, 255)
    for x in range(16):
        for y in range(16):
            if (x in (0, 15) and y in (0, 15)):
                continue
            im.putpixel((x, y), tile)
    f = Frame()
    f.art(HEAD["front"], 2, 2)
    face(f, 2, 2, "front", "open", "smile")
    if wink:
        f.rect(10, 8, 1, 2, "S"); f.rect(10, 9, 2, 1, "E")
    f.rect(4, 14, 8, 2, "J"); f.rect(6, 14, 4, 1, "C")
    for q, c in f.px.items():
        if q[0] < 16 and q[1] < 16:
            im.putpixel(q, c + (255,))
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gif").mkdir(exist_ok=True)
    manifest, css, sheets = {}, [], []
    css.append("/* Made by sprites.py. Use: <i class=\"px\" data-a=\"wave\"></i>. Set --s for the scale (whole numbers stay sharp). */\n"
               ".px{--s:2;display:inline-block;width:calc(40px*var(--s));height:calc(40px*var(--s));background-repeat:no-repeat;"
               "background-size:auto 100%;image-rendering:crisp-edges;image-rendering:pixelated;flex:none}\n"
               ".px.flip{transform:scaleX(-1)}\n")
    for name, (fn, fps, use) in ACTIONS.items():
        frames = fn()
        n = len(frames)
        for suffix, col in OUTLINE.items():
            strip = Image.new("RGBA", (W * n, H), (0, 0, 0, 0))
            ims = [f.image(col) for f in frames]
            for i, im in enumerate(ims):
                strip.paste(im, (i * W, 0))
            strip.save(OUT / f"{name}{suffix}.png", optimize=True)
            if suffix == "":
                sheets.append((name, ims))
                big = [im.resize((W * 4, H * 4), Image.NEAREST) for im in ims]
                big[0].save(OUT / "gif" / f"{name}.gif", save_all=True, append_images=big[1:], duration=round(1000 / fps),
                            loop=0, disposal=2, transparency=0)
        manifest[name] = {"frames": n, "fps": fps, "seconds": round(n / fps, 3), "size": W, "use": use}
        css.append(f'.px[data-a="{name}"]{{background-image:url({name}.png);animation:px-{name} {n / fps:.3g}s steps({n}) infinite}}\n'
                   f':root[data-theme="dark"] .px[data-a="{name}"]{{background-image:url({name}-dark.png)}}\n'
                   f"@keyframes px-{name}{{to{{background-position-x:calc({-W * n}px*var(--s))}}}}\n")
    css.append(".pxi{display:inline-block;width:48px;height:48px;background-size:100% 100%;image-rendering:crisp-edges;image-rendering:pixelated;flex:none}\n")
    for name in ICONS:
        for suffix, col in OUTLINE.items():
            icon(name, col).save(OUT / f"icon-{name}{suffix}.png", optimize=True)
        css.append(f'.pxi[data-i="{name}"]{{background-image:url(icon-{name}.png)}}\n'
                   f':root[data-theme="dark"] .pxi[data-i="{name}"]{{background-image:url(icon-{name}-dark.png)}}\n')
    css.append("@media (prefers-reduced-motion:reduce){.px{animation:none!important}}\n")
    (OUT / "sprites.css").write_text("".join(css), encoding="utf-8")
    (OUT / "sprites.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")

    # preview sheet: every frame, on the light and the dark page colour
    rows = len(sheets)
    cols = max(len(ims) for _, ims in sheets)
    sc = 3
    sheet = Image.new("RGBA", (cols * W * sc, rows * H * sc * 1), (236, 246, 240, 255))
    for r, (name, ims) in enumerate(sheets):
        for c, im in enumerate(ims):
            sheet.alpha_composite(im.resize((W * sc, H * sc), Image.NEAREST), (c * W * sc, r * H * sc))
    sheet.save(OUT / "preview.png", optimize=True)

    # one GIF with every action, for a quick look
    sc, cols = 3, 5
    rows = -(-len(sheets) // cols)
    reel = []
    for t in range(24):
        im = Image.new("RGBA", (cols * W * sc, rows * H * sc), (236, 246, 240, 255))
        for k, (name, ims) in enumerate(sheets):
            fps = ACTIONS[name][1]
            fr = ims[int(t * fps / 8) % len(ims)]
            im.alpha_composite(fr.resize((W * sc, H * sc), Image.NEAREST), ((k % cols) * W * sc, (k // cols) * H * sc))
        reel.append(im.convert("P", palette=Image.ADAPTIVE, colors=64))
    reel[0].save(OUT / "all-actions.gif", save_all=True, append_images=reel[1:], duration=125, loop=0)

    # favicons
    fav, wink = favicon(), favicon(True)
    for size in (32, 48, 192):
        fav.resize((size, size), Image.NEAREST).save(IMG / f"favicon-{size}.png", optimize=True)
    wink.resize((32, 32), Image.NEAREST).save(IMG / "favicon-wink-32.png", optimize=True)
    touch = Image.new("RGBA", (180, 180), (191, 232, 220, 255))
    touch.alpha_composite(fav.resize((176, 176), Image.NEAREST), (2, 2))
    touch.convert("RGB").save(IMG / "apple-touch-icon.png", optimize=True)
    fav.resize((48, 48), Image.NEAREST).save(IMG / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    import base64, io
    buf = io.BytesIO(); fav.resize((64, 64), Image.NEAREST).save(buf, format="PNG")
    (IMG / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><image width="64" height="64" style="image-rendering:pixelated" href="data:image/png;base64,'
                                     + base64.b64encode(buf.getvalue()).decode() + '"/></svg>', encoding="utf-8")
    total = sum(p.stat().st_size for p in OUT.glob("*.png") if p.name != "preview.png")
    print(f"{len(ACTIONS)} actions, strips {total // 1024} KB in {OUT}")


if __name__ == "__main__":
    main()
