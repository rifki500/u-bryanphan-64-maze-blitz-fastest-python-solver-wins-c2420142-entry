"""64-Maze Blitz: exact shortest-path solver for batches of grid mazes.

Reads the batch from /input/<id>.in and writes one answer per line to
/output/<id>.out (standard input/output are not used).

Two exact breadth-first searches, both layer by layer over a flat grid
padded with walls, so no bounds check is ever needed and a step can never
wrap to the next row:

* plain: one search from S, visited cells overwritten with 0 in the grid
  bytearray, distance kept as the layer count.  Cheapest per cell.
* bidir: searches from S and from E at once, one layer each per round.
  Visited cells are overwritten with 1 (from S) or 2 (from E); a second
  list holds distances, sign-encoded (positive distance + 1 from S,
  negative -(distance + 1) from E), so a cell the other side reached
  gives its distance straight away.  When a layer touches a cell the
  other side reached, that is a real path length; the smallest such
  length over the whole round is the answer (a shorter path would have
  to cross the same round's frontier).  A side whose frontier runs dry
  with no meeting means E is unreachable.

Which search runs is picked per maze, from two cheap facts: the
Manhattan distance m between S and E, and the number of open cells.
When m*m is below the open-cell count the two half-balls are smaller
than the one full ball, so bidir visits fewer cells; otherwise plain is
cheaper per cell and visits no more.  One exception: when E sits in a
tiny walled pocket, plain would walk the whole open area while bidir
stops as soon as the pocket side runs dry, so a bounded flood fill from
E (under 128 cells) overrides the choice to bidir.

Standard library only.  Deterministic.
"""

import os

WALL = 35  # ord('#')
POCKET_LIMIT = 128


def solve_plain(g, s, e, w):
    """Minimum S->E steps, or -1.  g is the padded bytearray grid (mutated)."""
    g[s] = 0
    cur = [s]
    d = 0
    while cur:
        nxt = []
        d += 1
        for p in cur:
            q = p - 1
            if g[q] > 35:
                if q == e:
                    return d
                g[q] = 0
                nxt.append(q)
            q = p + 1
            if g[q] > 35:
                if q == e:
                    return d
                g[q] = 0
                nxt.append(q)
            q = p - w
            if g[q] > 35:
                if q == e:
                    return d
                g[q] = 0
                nxt.append(q)
            q = p + w
            if g[q] > 35:
                if q == e:
                    return d
                g[q] = 0
                nxt.append(q)
        cur = nxt
    return -1


def solve_bidir(g, dist, s, e, w):
    """Minimum S->E steps, or -1.  g is the padded bytearray grid (mutated)."""
    g[s] = 1
    g[e] = 2
    dist[s] = 1
    dist[e] = -1
    fs = [s]
    fe = [e]
    ds = 0
    de = 0
    while fs and fe:
        best = None
        # --- one layer from S (cells at distance ds) ---
        nxt = []
        ap = nxt.append
        nd = ds + 2  # stored distance of newly found cells (dist + 1)
        for p in fs:
            q = p - 1
            v = g[q]
            if v > 35:
                g[q] = 1
                dist[q] = nd
                ap(q)
            elif v == 2:
                c = ds - dist[q]
                if best is None or c < best:
                    best = c
            q = p + 1
            v = g[q]
            if v > 35:
                g[q] = 1
                dist[q] = nd
                ap(q)
            elif v == 2:
                c = ds - dist[q]
                if best is None or c < best:
                    best = c
            q = p - w
            v = g[q]
            if v > 35:
                g[q] = 1
                dist[q] = nd
                ap(q)
            elif v == 2:
                c = ds - dist[q]
                if best is None or c < best:
                    best = c
            q = p + w
            v = g[q]
            if v > 35:
                g[q] = 1
                dist[q] = nd
                ap(q)
            elif v == 2:
                c = ds - dist[q]
                if best is None or c < best:
                    best = c
        fs = nxt
        ds += 1
        if not fs and best is None:
            return -1
        # --- one layer from E (cells at distance de) ---
        nxt = []
        ap = nxt.append
        nd = de + 2
        for p in fe:
            q = p - 1
            v = g[q]
            if v > 35:
                g[q] = 2
                dist[q] = -nd
                ap(q)
            elif v == 1:
                c = de + dist[q]
                if best is None or c < best:
                    best = c
            q = p + 1
            v = g[q]
            if v > 35:
                g[q] = 2
                dist[q] = -nd
                ap(q)
            elif v == 1:
                c = de + dist[q]
                if best is None or c < best:
                    best = c
            q = p - w
            v = g[q]
            if v > 35:
                g[q] = 2
                dist[q] = -nd
                ap(q)
            elif v == 1:
                c = de + dist[q]
                if best is None or c < best:
                    best = c
            q = p + w
            v = g[q]
            if v > 35:
                g[q] = 2
                dist[q] = -nd
                ap(q)
            elif v == 1:
                c = de + dist[q]
                if best is None or c < best:
                    best = c
        fe = nxt
        de += 1
        if best is not None:
            return best
        if not fs or not fe:
            return -1
    return -1


def e_pocket(g, dist, e, w):
    """True when E's open component holds under POCKET_LIMIT cells.

    A bounded flood fill from E.  dist is scratch (left all zero).
    """
    touched = [e]
    dist[e] = 1
    frontier = [e]
    n = 0
    while frontier:
        nxt = []
        for p in frontier:
            n += 1
            if n >= POCKET_LIMIT:
                for q in touched:
                    dist[q] = 0
                return False
            q = p - 1
            if g[q] > 35 and dist[q] == 0:
                dist[q] = 1
                touched.append(q)
                nxt.append(q)
            q = p + 1
            if g[q] > 35 and dist[q] == 0:
                dist[q] = 1
                touched.append(q)
                nxt.append(q)
            q = p - w
            if g[q] > 35 and dist[q] == 0:
                dist[q] = 1
                touched.append(q)
                nxt.append(q)
            q = p + w
            if g[q] > 35 and dist[q] == 0:
                dist[q] = 1
                touched.append(q)
                nxt.append(q)
        frontier = nxt
    for q in touched:
        dist[q] = 0
    return True


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    lines = data.split(b"\n")
    t = int(lines[0])
    pos = 1
    ans = []
    for _ in range(t):
        r, c = map(int, lines[pos].split())
        pos += 1
        w = c + 2
        n = (r + 2) * w
        g = bytearray(b"#" * n)
        dist = [0] * n
        s = -1
        e = -1
        walls = 0
        base = w
        for _ in range(r):
            row = lines[pos]
            pos += 1
            g[base:base + c] = row
            walls += row.count(35)
            j = row.find(83)  # 'S'
            if j >= 0:
                s = base + j
            j = row.find(69)  # 'E'
            if j >= 0:
                e = base + j
            base += w
        sx = s % w - 1
        sy = s // w - 1
        ex = e % w - 1
        ey = e // w - 1
        m = abs(sx - ex) + abs(sy - ey)
        if m * m < r * c - walls or e_pocket(g, dist, e, w):
            ans.append(solve_bidir(g, dist, s, e, w))
        else:
            ans.append(solve_plain(g, s, e, w))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(("\n".join(map(str, ans)) + "\n").encode())


if __name__ == "__main__":
    main()
