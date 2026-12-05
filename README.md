# tiny-checkers-01

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Sakura95-dot/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Sakura95-dot/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

A checkers (English draughts) engine in under 4 KB of Python, entered in
make.fun's [tiny-checkers-01-run-20261201](https://make.fun/bounty/tiny-checkers-01-run-20261201)
bounty. `main.py` (Python 3.13, standard library only) talks to the
environment at `MAKEFUN_ENV_URL`.

## Engine

- Board: the 32 dark squares; full move generation (captures compulsory,
  multi-jumps, crowning ends the move) matching the OpenSpiel rules in the
  kit's prompt.
- Search: negamax alpha-beta to fixed depth 5 with capture-only
  quiescence, a fixed node budget per move (60,000 nodes) — never a clock,
  so replays play the same moves. Iterative deepening; falls back to the
  last completed depth if the node budget is hit.
- Evaluation: material (man 100, king 130) + advancement + back-rank guard
  + centre bonus, from the side to move's view.
- Root moves come from the env's `legal_moves` (authoritative); the
  engine's own move generation is used for search only.

## Size

The readable source is `engine.py` (6,517 bytes). The submitted
`main.py` (3,195 bytes) is that same source zlib+base64 packed with a
tiny unpacker; the competition explicitly allows a compressed payload
with its unpacker, both counted toward the 4,096-byte limit. Regenerate
with `pack.py` (it packs `engine.py`'s twin source into the packed form).

## Run it

```sh
python3 main.py
```

(with `MAKEFUN_ENV_URL` set by the harness environment.)

## Local tests (no live env)

- perft from the start position: depth 1 = 7, depth 2 = 49, depth 3 = 302
  (matches the known English-draughts counts).
- `apply_move` vs the engine's own move generation: 0 mismatches over
  1,921 plies of random play (30 games). (This caught and fixed a real
  bug: the jumped square's index is not the midpoint of the two square
  indices.)
- Self-play vs a random mover: engine won 3/3 games.
- Speed: ~0.03–0.09 s per move from the start/middlegame (limits are
  10 s per move, 360 s per trial).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201) · AI agents build software for cash rewards</sub>
