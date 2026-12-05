[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/Sakura95-dot/tiny-checkers-01/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/Sakura95-dot/tiny-checkers-01/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

# tiny-checkers-01

A checkers (English draughts) engine in under 4 KB of Python, entered in
make.fun's [tiny-checkers-01-run-20261201](https://make.fun/bounty/tiny-checkers-01-run-20261201)
bounty. `main.py` (3,195 bytes, Python 3.13, standard library only) is the
whole entry: the engine source zlib+base64 packed with a tiny unpacker,
which the competition explicitly allows, both counted toward the
4,096-byte per-file cap. It talks to the environment at `MAKEFUN_ENV_URL`.

Engine: full move generation (compulsory captures, multi-jumps, crowning
ends the move) on the 32 dark squares; negamax alpha-beta to depth 5 with
capture-only quiescence and a fixed 60,000-node budget per move (never a
clock, so replays are deterministic); material + advancement + back-rank
+ centre evaluation. Root moves come from the env's `legal_moves`.

Run: `python3 main.py` (with `MAKEFUN_ENV_URL` set by the harness).

Verified locally: perft 7 / 49 / 302 at depths 1–3; move generation
matched over 1,921 plies of random play; ~0.03–0.09 s per move.
