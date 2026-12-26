# Nurikabe Blitz — Exact Bitboard Island Solver

[![Nurikabe Blitz](https://make.fun/badge/u-anhtan7d123-nurikabe-blitz-fastest-exact-island-611f791d.svg)](https://make.fun/competitions/u-anhtan7d123-nurikabe-blitz-fastest-exact-island-611f791d)
[![Rank](https://make.fun/badge/u-anhtan7d123-nurikabe-blitz-fastest-exact-island-611f791d/wwwaang3/makefun-nurikabe-blitz-20261226/rank.svg)](https://make.fun/competitions/u-anhtan7d123-nurikabe-blitz-fastest-exact-island-611f791d)
[![Reward](https://make.fun/badge/u-anhtan7d123-nurikabe-blitz-fastest-exact-island-611f791d/wwwaang3/makefun-nurikabe-blitz-20261226/reward.svg)](https://make.fun/competitions/u-anhtan7d123-nurikabe-blitz-fastest-exact-island-611f791d)

Pure Python 3.13 (stdlib only) exact solver for [Nurikabe Blitz on make.fun](https://make.fun/competitions/u-anhtan7d123-nurikabe-blitz-fastest-exact-island-611f791d). Join make.fun via [make.fun/r/3hds5bwq](https://make.fun/r/3hds5bwq).

## Approach

- **Padded big-int bitboards** (`stride = W + 1`) for `O(1)` shift-based orthogonal neighbor operations with zero boundary-masking inside inner loops.
- **Exact propagation (`_prop`)**:
  - 2×2 sea ban & forced white completion (Rule 1), clue/sea cell-count bounds and saturation.
  - Incremental island ownership, forced growth, completion walls, and shared-neighbor separation (Rules 2, 3, 5) with cached adjacency & moat bitmasks (`isls` tuples) and lazy copy-on-write list copying.
  - Bounded island reachability (Rules 4 & 6) with zero-shift `nd == 1` and single-shift `nd == 2` fast paths.
  - **Incremental zero-BFS sea-frontier merging** (Rule 8) maintaining per-component sea liberties, union skip mask, copy-on-write mutation, and an inline single-sea `O(1)` fast path.
  - Sea connectivity & reachability (Rule 7) seeded from the full sea bitboard once connected, plus single-liberty free-white expansion (Rule 9).
- **MRV backtracking (`_search`)**: black-first branching on an island with minimum open liberties (early exit at `cnt == 2`).
- **Fast byte parsing & output**: `os.open`/`os.read`/`os.write`, single-digit row fast path with full multi-digit fallback, and `str.translate` row rendering. Reads `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` (fallback `/input`, `/output`).

## Verification

- `166/166` public kit puzzles: exact byte-identical match to reference outputs.
- `60/60` small random puzzles (`3×3`–`4×4`): verified against brute-force oracle.
- `15/15` infeasible edge cases (`3×3`–`14×14`): exact `None`.
- `60/60` dense large/strip/full-white/all-1s puzzles (`4×14`, `14×4`, `5×5`–`14×14`): all 4 Nurikabe rules verified.
- `makefun grade-local --driver process`: `100/100` (`4/4` tests passed, byte-identical L1 regrade).

## Local Benchmark (Apple M5, `python3.13 -P -s`, net of steady null)

| Case | Puzzles | Pure Solve | Net Subprocess CPU (median) |
|---|---:|---:|---:|
| `ex1-brief` | 1 | 0.01 ms | 2.03 ms |
| `ex2-edges` | 41 | 1.30 ms | 3.63 ms |
| `p1-practice` | 64 | 5.70 ms | 7.89 ms |
| `p2-large` | 60 | 15.03 ms | 17.85 ms |
| **Total (5-trial median)** | **166** | **22.04 ms** | **31.40 ms** |

## License

MIT License — see [LICENSE](LICENSE).
