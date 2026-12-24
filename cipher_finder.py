import math
import random
import subprocess
import sys
from itertools import permutations
from pathlib import Path

CIPHERTEXT = [
    "renntorxynisxnqaiofsr",
    "kygiycifkoadc",
    "inzxwulllplkoadiaprbxr",
    "reqrylywrerorogiynolrzbrgaya",
    "yceewyyndemyxrv",
    "yceesonseyqolvrtpsfqqx",
    "lunnodxkz",
    "ymadyymnuomyvromri",
    "eoxsixibtmwnr",
    "sasrozoydxycaozxhttywqsgsthrrwnd",
    "krxywynnfrxifouhkyydpgr",
    "yuuodadabxr",
]
FILENAME = "nwysxrmnnbzomky"
ALPHABET = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
BOOKS = [
    "https://www.gutenberg.org/cache/epub/84/pg84.txt",
    "https://www.gutenberg.org/cache/epub/1342/pg1342.txt",
    "https://www.gutenberg.org/cache/epub/1661/pg1661.txt",
]
BOOK_FOLDER = Path(__file__).resolve().parent / "cipher_books"
ITERATIONS = 300000
MAX_RESTARTS = 12


def to_numbers(text):
    return [ALPHABET.index(c) for c in text.upper().replace("J", "I") if c in ALPHABET]


def load_book(url):
    path = BOOK_FOLDER / url.rsplit("/", 1)[1]
    if not path.exists():
        BOOK_FOLDER.mkdir(exist_ok=True)
        data = subprocess.run(["curl", "-fsSL", url], check=True, stdout=subprocess.PIPE).stdout
        path.write_bytes(data)
    return path.read_text(encoding="utf-8", errors="ignore")


def load_scores():
    counts = [0] * 25 ** 4
    total = 0
    for url in BOOKS:
        letters = to_numbers(load_book(url))
        for a, b, c, d in zip(letters, letters[1:], letters[2:], letters[3:]):
            counts[((a * 25 + b) * 25 + c) * 25 + d] += 1
            total += 1
    floor = math.log10(0.01 / total)
    return [math.log10(n / total) if n else floor for n in counts]


def build_sources(strings):
    sources = []
    start = 0
    for string in strings:
        size = len(string)
        for k in range(size):
            row, col = k, size + k
            sources.append((start + row // 2, row % 2, start + col // 2, col % 2))
        start += size
    return sources


def decode(grid, cipher, sources):
    cell = [0] * 25
    for position, letter in enumerate(grid):
        cell[letter] = position
    coords = [(cell[c] // 5, cell[c] % 5) for c in cipher]
    return [grid[coords[a][i] * 5 + coords[b][j]] for a, i, b, j in sources]


def score(text, scores):
    return sum(
        scores[((a * 25 + b) * 25 + c) * 25 + d]
        for a, b, c, d in zip(text, text[1:], text[2:], text[3:])
    )


def anneal(cipher, sources, scores, rng):
    grid = list(range(25))
    rng.shuffle(grid)
    current = score(decode(grid, cipher, sources), scores)
    best, best_grid = current, grid[:]
    for step in range(ITERATIONS):
        temperature = 10 * (1 - step / ITERATIONS) + 0.2
        i, j = rng.sample(range(25), 2)
        grid[i], grid[j] = grid[j], grid[i]
        new = score(decode(grid, cipher, sources), scores)
        if new > current or rng.random() < math.exp((new - current) / temperature):
            current = new
            if current > best:
                best, best_grid = current, grid[:]
        else:
            grid[i], grid[j] = grid[j], grid[i]
    return best, "".join(ALPHABET[n] for n in best_grid)


def canonical(grid):
    return min(
        "".join(grid[r * 5 + c] for r in order for c in order)
        for order in permutations(range(5))
    )


def decode_string(grid, string):
    numbers = decode(to_numbers(grid), to_numbers(string), build_sources([string]))
    return "".join(ALPHABET[n] for n in numbers)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else random.randrange(10 ** 6)
    known = sys.argv[2].upper() if len(sys.argv) > 2 else None
    print("seed", seed)
    print("loading English letter statistics...", flush=True)
    scores = load_scores()
    rng = random.Random(seed)
    cipher = to_numbers("".join(CIPHERTEXT))
    sources = build_sources(CIPHERTEXT)
    results = []
    for restart in range(1, MAX_RESTARTS + 1):
        value, grid = anneal(cipher, sources, scores, rng)
        grid = canonical(grid)
        print("run", restart, "score", round(value / (len(cipher) - 3), 3), grid, flush=True)
        repeated = any(grid == other for _, other in results)
        results.append((value, grid))
        if repeated and grid == max(results)[1]:
            break
    grid = max(results)[1]
    print("\nGRID")
    for r in range(5):
        print(" ".join(grid[r * 5:r * 5 + 5]))
    print()
    for string in CIPHERTEXT + [FILENAME]:
        print(string, "->", decode_string(grid, string))
    if known:
        print("\nsame key as", known + ":", canonical(known) == grid)


if __name__ == "__main__":
    main()
