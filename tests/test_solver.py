import os
import random
import subprocess
import sys
import unittest
from collections import deque

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from main import solve_batch, solve_one

SAMPLE = b"2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n"


def reference(rows, R, C):
    start = end = None
    for r in range(R):
        for c in range(C):
            if rows[r][c:c + 1] == b"S":
                start = (r, c)
            if rows[r][c:c + 1] == b"E":
                end = (r, c)
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        if (r, c) == end:
            return dist[(r, c)]
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in dist \
                    and rows[nr][nc:nc + 1] != b"#":
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return -1


class SolverTests(unittest.TestCase):
    def test_sample(self):
        self.assertEqual(solve_batch(SAMPLE), ["8", "-1"])

    def test_adjacent(self):
        self.assertEqual(solve_one([b"SE"], 1, 2), 1)

    def test_fuzz(self):
        rng = random.Random(20261212)
        for _ in range(300):
            R = rng.randint(2, 90)
            C = rng.randint(2, 90)
            cells = [b"#" if rng.random() < 0.3 else b"."
                     for _ in range(R * C)]
            spos, epos = rng.sample(range(R * C), 2)
            cells[spos] = b"S"
            cells[epos] = b"E"
            rows = [b"".join(cells[r * C:(r + 1) * C]) for r in range(R)]
            self.assertEqual(solve_one(rows, R, C), reference(rows, R, C))

    def test_stdin_cli(self):
        here = os.path.dirname(os.path.abspath(__file__))
        proc = subprocess.run(
            [sys.executable, os.path.join(here, "..", "main.py"), "-"],
            input=SAMPLE, capture_output=True, timeout=30)
        self.assertEqual(proc.stdout.decode().split(), ["8", "-1"])


if __name__ == "__main__":
    unittest.main()
