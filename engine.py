import json, os, sys, urllib.request, urllib.error

ENV = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F = "abcdefgh"
# Neighbour tables: for each dark square and each diagonal direction,
# the adjacent square and the landing square of a jump over it (-1 if off board).
NB = {}
for i in range(32):
    r, f = i // 4, (i % 4) * 2 + (i // 4) % 2
    for d, (dr, df) in enumerate(((1, -1), (1, 1), (-1, -1), (-1, 1))):
        r1, f1 = r + dr, f + df
        j = r1 * 4 + f1 // 2 if 0 <= r1 < 8 and 0 <= f1 < 8 and (r1 + f1) % 2 == 0 else -1
        r2, f2 = r + 2 * dr, f + 2 * df
        k = r2 * 4 + f2 // 2 if 0 <= r2 < 8 and 0 <= f2 < 8 and (r2 + f2) % 2 == 0 else -1
        NB[(i, d)] = (j, k)


def sq(i):
    r, f = i // 4, (i % 4) * 2 + (i // 4) % 2
    return F[f] + str(r + 1)


def idx(name):
    f, r = F.index(name[0]), int(name[1]) - 1
    return r * 4 + f // 2


def jumps(b, s, i, ch, path, out):
    """All complete jump paths starting from square i (ch on it)."""
    r = i // 4
    me = "bB" if s == "b" else "wW"
    foe = "wW" if s == "b" else "bB"
    dirs = range(4) if ch.isupper() else ((0, 1) if s == "b" else (2, 3))
    moved = False
    for d in dirs:
        j, k = NB[(i, d)]
        if j >= 0 and b[j] in foe and k >= 0 and b[k] == ".":
            moved = True
            nb = b[:j] + "." + b[j + 1:]
            nb = nb[:i] + "." + nb[i + 1:]
            nb = nb[:k] + ch + nb[k + 1:]
            # Crowning ends the move even if the new king could jump on.
            if (s == "b" and k // 4 == 7) or (s == "w" and k // 4 == 0):
                nb = nb[:k] + ch.upper() + nb[k + 1:]
                out.append((path + [k], nb))
            else:
                jumps(nb, s, k, ch, path + [k], out)
    if not moved and len(path) > 1:
        out.append((path, b))


def gen(b, s):
    """(move_string, new_board) pairs; captures compulsory when any exist."""
    me = "bB" if s == "b" else "wW"
    caps, qui = [], []
    for i, ch in enumerate(b):
        if ch not in me:
            continue
        dirs = range(4) if ch.isupper() else ((0, 1) if s == "b" else (2, 3))
        for d in dirs:
            j, k = NB[(i, d)]
            if j >= 0 and b[j] == ".":
                nb = b[:i] + "." + b[i + 1:]
                piece = ch.upper() if (s == "b" and j // 4 == 7) or (s == "w" and j // 4 == 0) else ch
                nb = nb[:j] + piece + nb[j + 1:]
                qui.append((sq(i) + sq(j), nb))
        js = []
        jumps(b, s, i, ch, [i], js)
        for path, nb in js:
            caps.append(("".join(sq(p) for p in path), nb))
    return caps if caps else qui


def ev(b, s):
    """Centipawn score for the side to move: material + advancement."""
    t = 0
    for i, ch in enumerate(b):
        if ch == ".":
            continue
        r, f = i // 4, (i % 4) * 2 + (i // 4) % 2
        v = (130 if ch.isupper() else 100) + (0 if ch.isupper() else 6 * (r if ch == "b" else 7 - r))
        if (ch in "bB" and r == 0) or (ch in "wW" and r == 7):
            v += 4
        if 2 <= f <= 5:
            v += 2
        t += v if ch in "bB" else -v
    return t if s == "b" else -t


NODES = [0]
CAP = 60000  # fixed node budget per move: deterministic, never a clock


class Cut(Exception):
    pass


def caps(b, s):
    """Capture moves only: (move_string, new_board) pairs, possibly empty."""
    me = "bB" if s == "b" else "wW"
    out = []
    for i, ch in enumerate(b):
        if ch not in me:
            continue
        js = []
        jumps(b, s, i, ch, [i], js)
        for path, nb in js:
            out.append(("".join(sq(p) for p in path), nb))
    return out


def search(b, s, d, a, be):
    NODES[0] += 1
    if NODES[0] > CAP:
        raise Cut()
    opp = "w" if s == "b" else "b"
    if d == 0:
        # Quiescence: stand pat, then captures only.
        v = ev(b, s)
        if v >= be:
            return v
        a = max(a, v)
        for _, nb in caps(b, s):
            v = -search(nb, opp, 0, -be, -a)
            if v > a:
                a = v
                if a >= be:
                    return a
        return a
    ms = gen(b, s)
    if not ms:
        return -100000 - d
    best = -1000000
    for _, nb in ms:
        v = -search(nb, opp, d - 1, -be, -a)
        if v > best:
            best = v
        if best > a:
            a = best
        if a >= be:
            break
    return best


def apply_move(b, s, mv):
    """Apply an env move string to a board; returns the new board."""
    path = [idx(mv[i:i + 2]) for i in range(0, len(mv), 2)]
    ch = b[path[0]]
    nb = b[:path[0]] + "." + b[path[0] + 1:]
    for a, c in zip(path, path[1:]):
        ra, fa = a // 4, (a % 4) * 2 + (a // 4) % 2
        rc, fc = c // 4, (c % 4) * 2 + (c // 4) % 2
        if abs(rc - ra) == 2:  # a jump: remove the jumped piece
            rm, fm = (ra + rc) // 2, (fa + fc) // 2
            mid = rm * 4 + fm // 2
            nb = nb[:mid] + "." + nb[mid + 1:]
    last = path[-1]
    piece = ch.upper() if (s == "b" and last // 4 == 7) or (s == "w" and last // 4 == 0) else ch
    return nb[:last] + piece + nb[last + 1:]


def choose(b, s, legal):
    """Best root move by iterative deepening to fixed depth 5."""
    best = legal[0]
    opp = "w" if s == "b" else "b"
    for depth in range(1, 6):
        NODES[0] = 0
        scored = []
        try:
            for mv in legal:
                nb = apply_move(b, s, mv)
                v = -search(nb, opp, depth - 1, -1000000, 1000000)
                scored.append((v, mv))
        except Cut:
            break
        if scored:
            scored.sort(key=lambda x: -x[0])
            best = scored[0][1]
    return best


def post(path, body):
    req = urllib.request.Request(
        ENV + path, data=json.dumps(body).encode(), headers={"content-type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        sys.exit(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')}")


while True:
    g = post("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        pos = g["position"].split()
        g = post("/move", {"game": g["game"], "move": choose(pos[0], pos[1], g["legal_moves"])})
    print(f"game {g['game']}: {g['outcome']} by {g['reason']}", file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost", file=sys.stderr)
