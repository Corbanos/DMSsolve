
import sys

GRID = "UMFLCVRTYHKZBWGXEIAODSQNP"


def decode(text):
    text = [c for c in text.upper().replace("J", "I") if c in GRID]

    coords = [n for c in text for n in divmod(GRID.index(c), 5)]

    half = len(text)
    return "".join(GRID[r * 5 + c] for r, c in zip(coords[:half], coords[half:]))


if __name__ == "__main__":
    for string in sys.argv[1:] or ["nwysxrmnnbzomky", "lunnodxkz"]:
        print(string, "->", decode(string))
