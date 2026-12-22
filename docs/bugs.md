# Bugs from playtests

One checklist line per report: ticked with the fix, or with the ruling when it stays.

## 2026-12-23 playtest of the release candidate (build sha1 02c8d0412329)

Three playtesters from a cold boot: the scenario for one player from intro to credits (all 28 captions seen, stages and bosses
won with `tools/debug/cheat.lua`); game over, continue, passwords and the scenario for two players up to stage 8; VS mode with
2, 3 and 4 players. No blockers, no Japanese left, no wrong text. Evidence: `work/play/rc_*/NNNN.png`.

- [x] `rc_over` 0018 - text - game over: at the lowest point of its wave, the E and O of the heading covered the top of PASSWORD.
  Fixed: the wave is 16 px deep instead of 20 (`tools/layout.py`)

Not translation bugs, and the same on the original ROM: CONTINUE goes back to the first stage of the world, so the password
resumes later than it does; B confirms in the VS menus and Y goes back.
