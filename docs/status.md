# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon, not started. Last build: identity copy of the dump (2026-12-23).
- **Done:**
  - Phase 0 (setup): `rom.sha1`, pre-commit hook, build/check/smoke, MesenCE qa-3, asar 1.91, flips 198. Original dump
    passes `--selfcheck`; the in-session guard canary was blocked; Enter in the Mesen window acts as Start. A fresh
    clone copies `tools/emu-config/mesen-settings.json` to `tools/mesen/settings.json`.
- **Next:** phase 1 recon. Seen so far on the original:
  - Idle boot (`emu.py` frames): INTEC logo ~f300-500, intro cutscene from ~f700 with a line of text under the picture
    from ~f1200 and a drawn katakana sound effect (ボワン) in the picture. Start during the intro skips to the title.
  - Title: Japanese logo, but `Push Start` and the copyright line (1995 INTEC, MINT) are already English.
  - Header at $7FC0: LoROM, 1 MiB, no SRAM.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
