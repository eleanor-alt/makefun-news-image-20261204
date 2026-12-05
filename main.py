"""News image for Friday 4 December 2026.

Renders one 1024x1024 PNG that sums up the day's world news: a masthead,
a lead story from the Strait of Hormuz, and a two-column grid of ten more
stories, all drawn with a small built-in 5x7 pixel typeface. The PNG bytes
are produced with the standard library only (zlib + struct), so the program
runs with no network and no installed packages, and two runs produce the
same bytes.

Run:  python3 main.py
Writes entry.png next to this file, or into $MAKEFUN_OUTPUT_DIR when set.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- palette
CREAM = (246, 241, 231)
NAVY = (20, 33, 61)
RED = (200, 16, 46)
INK = (24, 24, 24)
GREY = (96, 96, 96)
RULE = (214, 205, 190)

WIDTH = 1024
HEIGHT = 1024

# ------------------------------------------------------- 5x7 pixel glyphs
# Each glyph is seven rows of five cells; "1" is on, "0" is off.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}

CHAR_W = 6  # 5 glyph columns + 1 blank column, before scaling


def char_advance(scale):
    return CHAR_W * scale


def text_width(text, scale):
    return len(text) * char_advance(scale) - scale


# ------------------------------------------------------------ drawing board
class Board:
    """A plain RGB pixel buffer with rectangle and scaled-text drawing."""

    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        self.pixels = bytearray(background * (width * height))

    def _set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def fill(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def text(self, x, y, string, scale, colour):
        cx = x
        for ch in string:
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for row_i, row in enumerate(glyph):
                for col_i, cell in enumerate(row):
                    if cell == "1":
                        self.fill(cx + col_i * scale, y + row_i * scale,
                                  scale, scale, colour)
            cx += char_advance(scale)
        return cx

    def text_centred(self, centre_x, y, string, scale, colour):
        w = text_width(string, scale)
        return self.text(centre_x - w // 2, y, string, scale, colour)


def wrap_words(text, max_chars):
    """Greedy word wrap returning a list of lines, each <= max_chars."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if len(trial) <= max_chars:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def fit_lines(text, width_px, scale):
    """Wrap text so each line fits width_px at the given scale."""
    max_chars = max(1, width_px // char_advance(scale))
    return wrap_words(text, max_chars)


# ------------------------------------------------------------- PNG encoding
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(board):
    header = struct.pack(">IIBBBBB", board.width, board.height, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = board.width * 3
    for y in range(board.height):
        raw.append(0)  # filter: none
        raw += board.pixels[y * stride:(y + 1) * stride]
    body = b"\x89PNG\r\n\x1a\n"
    body += _chunk(b"IHDR", header)
    body += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    body += _chunk(b"IEND", b"")
    return body


# ------------------------------------------------------------------- stories
# Every story below was reported on Friday 4 December 2026 and cross-checked
# across at least three independent roundups (AP, Reuters, BBC, Xinhua,
# Just Security's Early Edition, Level Headlines' daily brief).
LEAD_TAG = "LEAD - STRAIT OF HORMUZ"
LEAD_HEADLINE = (
    "IRAN SAYS THREE TANKERS HIT NAVAL MINES AND CATCH FIRE "
    "IN THE STRAIT OF HORMUZ"
)
LEAD_SUB = (
    "U.S. SAYS IT STRUCK AN IRANIAN MINE-LAYING SEA DRONE; "
    "THE TANKER CLAIMS ARE UNVERIFIED"
)

# (tag, headline) pairs for the grid, two columns by five rows.
GRID = [
    ("RUSSIA",
     "BLAST AT SAROV NUCLEAR CENTRE KILLS 5; OFFICIALS SAY NO LEAK"),
    ("INDONESIA",
     "AT LEAST 62 KILLED IN RIOTS IN PAPUA REGION, POLICE SAY"),
    ("EUROPE",
     "KREMLIN READS OUT FAKE MACRON-BURNHAM CALL; LONDON AND PARIS DENY IT"),
    ("EUROPE",
     "ABOUT 40 NATIONS VOW TOUGHER CLAMPDOWN ON SHADOW FLEET"),
    ("U.S.",
     "TRUMP SIGNS 63 PARDONS AND COMMUTATIONS"),
    ("U.S.",
     "SECOND JUDGE BLOCKS TRUMP ARCH NEAR ARLINGTON CEMETERY"),
    ("U.S.",
     "DEMOCRAT JAKE JOHNSON FLIPS MINNESOTA SEAT AFTER RECOUNT"),
    ("ECONOMY",
     "U.S. EMPLOYERS CUT 6,000 JOBS IN NOVEMBER; JOBLESS RATE 4%"),
    ("TECH",
     "NVIDIA SHARES SLIDE ON REPORT OF DELAYED QUARTERLY FILING"),
    ("TECH",
     "DOORDASH SAYS CUSTOMER DATA EXPOSED IN AI-AIDED CYBERATTACK"),
]

FOOTER = "FRIDAY 4 DECEMBER 2026 - ONE IMAGE, ONE DAY"
SOURCES = "SOURCES: AP / REUTERS / BBC / XINHUA"


# -------------------------------------------------------------------- render
def render():
    board = Board(WIDTH, HEIGHT, CREAM)

    # Masthead.
    board.fill(0, 0, WIDTH, 150, NAVY)
    board.text(40, 26, "THE WORLD IN ONE DAY", 5, CREAM)
    board.text(40, 84, "4 DECEMBER 2026", 5, CREAM)
    board.text(40 + text_width("4 DECEMBER 2026  ", 5), 84, "FRIDAY", 5, RED)
    board.fill(0, 150, WIDTH, 6, RED)

    # Lead story.
    y = 176
    board.fill(40, y + 2, 12, 12, RED)
    board.text(62, y, LEAD_TAG, 3, RED)
    y += 34
    for line in fit_lines(LEAD_HEADLINE, WIDTH - 80, 4):
        board.text(40, y, line, 4, INK)
        y += 36
    y += 4
    for line in fit_lines(LEAD_SUB, WIDTH - 80, 2):
        board.text(40, y, line, 2, GREY)
        y += 20
    board.fill(40, 348, WIDTH - 80, 2, RULE)

    # Grid of ten stories, two columns.
    grid_top = 372
    row_h = 118
    col_w = (WIDTH - 80) // 2
    for idx, (tag, headline) in enumerate(GRID):
        col = idx % 2
        row = idx // 2
        x = 40 + col * col_w
        cell_y = grid_top + row * row_h
        if row:
            board.fill(x, cell_y - 12, col_w - 24, 2, RULE)
        board.fill(x, cell_y + 2, 10, 10, RED)
        board.text(x + 18, cell_y, tag, 2, RED)
        lines = fit_lines(headline, col_w - 24, 3)
        ly = cell_y + 26
        for line in lines[:3]:
            board.text(x, ly, line, 3, INK)
            ly += 25

    # Footer: red rule, date line, and the sources the stories were checked in.
    board.fill(0, 962, WIDTH, 5, RED)
    board.text_centred(WIDTH // 2, 978, FOOTER, 2, INK)
    board.text_centred(WIDTH // 2, 1000, SOURCES, 2, GREY)
    return board


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(render())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
