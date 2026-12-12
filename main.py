#!/usr/bin/env python3
"""64-Maze Blitz solver: exact shortest S->E path per maze, or -1.

Grading mode (no arguments): reads every /input/<id>.in file and writes
answers to /output/<id>.out. Directories can be overridden with
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR.

Sample mode: `python3 main.py < sample.txt` reads a batch from stdin and
writes answers to stdout. `python3 main.py in.txt out.txt` uses explicit
paths.

Input format: line 1 is T, then per maze a line "R C" followed by R rows
of C characters ('.' open, '#' wall, 'S' start, 'E' exit).

Method: bidirectional breadth-first search on raw bytes. Each maze is
embedded in a padded frame of '#' cells, so neighbour checks need no
bounds tests in the inner loop. Small mazes use plain level-by-level BFS
with early exit; large mazes expand the smaller frontier from both ends.
Standard library only, deterministic output.
"""

import os
import sys
from collections import deque


def solve_one(rows, R, C):
    """rows: list of bytes length R, each length C. Returns int distance."""
    W = C + 2
    wall = b"#" * W
    grid = bytearray(wall)
    for row in rows:
        grid += b"#" + row + b"#"
    grid += wall
    start = grid.find(83)  # 'S'
    end = grid.find(69)    # 'E'
    if start < 0 or end < 0:
        return -1
    if start == end:
        return 0
    n = len(grid)
    if R * C <= 4096:
        dist = [-1] * n
        dist[start] = 0
        q = deque([start])
        while q:
            cur = q.popleft()
            d = dist[cur] + 1
            for nb in (cur - W, cur + W, cur - 1, cur + 1):
                if dist[nb] < 0 and grid[nb] != 35:  # '#'
                    if nb == end:
                        return d
                    dist[nb] = d
                    q.append(nb)
        return -1
    # Bidirectional BFS, expanding the smaller frontier.
    dist_a = [-1] * n
    dist_b = [-1] * n
    dist_a[start] = 0
    dist_b[end] = 0
    front_a = [start]
    front_b = [end]
    best = -1
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            front, dist, other = front_a, dist_a, dist_b
            is_a = True
        else:
            front, dist, other = front_b, dist_b, dist_a
            is_a = False
        nxt = []
        for cur in front:
            d = dist[cur] + 1
            if best >= 0 and d + 1 > best:
                continue
            for nb in (cur - W, cur + W, cur - 1, cur + 1):
                if grid[nb] == 35:  # '#'
                    continue
                if other[nb] >= 0:
                    total = d + other[nb]
                    if best < 0 or total < best:
                        best = total
                elif dist[nb] < 0:
                    dist[nb] = d
                    nxt.append(nb)
        if is_a:
            front_a = nxt
        else:
            front_b = nxt
        # Frontiers advance one level at a time; once the sum of the two
        # frontier depths reaches the best meeting found, it is optimal.
        if best >= 0:
            da = dist_a[front_a[0]] if front_a else 1 << 30
            db = dist_b[front_b[0]] if front_b else 1 << 30
            if da + db >= best:
                return best
    return best


def solve_batch(data):
    """data: bytes of a whole batch. Returns list of answer strings."""
    lines = data.split(b"\n")
    idx = 0
    total = len(lines)
    while idx < total and not lines[idx].strip():
        idx += 1
    if idx >= total:
        return []
    t = int(lines[idx].strip())
    idx += 1
    out = []
    for _ in range(t):
        while idx < total and not lines[idx].strip():
            idx += 1
        if idx >= total:
            break
        parts = lines[idx].split()
        idx += 1
        R, C = int(parts[0]), int(parts[1])
        rows = []
        for _ in range(R):
            row = lines[idx].rstrip(b"\r") if idx < total else b""
            idx += 1
            if len(row) < C:
                row = row + b"#" * (C - len(row))
            rows.append(row[:C])
        out.append(str(solve_one(rows, R, C)))
    return out


def main(argv):
    if len(argv) >= 3:
        with open(argv[1], "rb") as fh:
            answers = solve_batch(fh.read())
        with open(argv[2], "w") as fh:
            fh.write("\n".join(answers) + "\n")
        return 0
    if len(argv) == 2 and argv[1] == "-":
        answers = solve_batch(sys.stdin.buffer.read())
        sys.stdout.write("\n".join(answers) + "\n")
        return 0
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        os.makedirs(out_dir, exist_ok=True)
        for name in sorted(os.listdir(in_dir)):
            if not name.endswith(".in"):
                continue
            with open(os.path.join(in_dir, name), "rb") as fh:
                answers = solve_batch(fh.read())
            out_name = name[:-3] + ".out"
            with open(os.path.join(out_dir, out_name), "w") as fh:
                fh.write("\n".join(answers) + "\n")
        return 0
    # No grading directory: fall back to stdin batch mode.
    answers = solve_batch(sys.stdin.buffer.read())
    sys.stdout.write("\n".join(answers) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
