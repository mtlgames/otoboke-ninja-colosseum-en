# Otoboke Ninja Colosseum English translation

Unofficial English fan translation of **Otoboke Ninja Colosseum** (SNES, Intec, 1995): the source text and tools
that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Story captions (intro, boss scenes, ending) | English |
| Title menu, VS mode, game over and password screens | English |
| Sound effects and words drawn into pictures | English |
| Credits, TIME, PAUSE | English in the original |
| Title logo and its copy in the menu wallpaper | Japanese (no official English logo exists) |
| Brush mark on the floor of the last arena, tiny marks on the thief's helmet in three far shots | Japanese (scenery, too small to read) |

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `gfx/` | Where each word sits in the ROM (the game's text is all graphics), palettes, English pictures. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ with Pillow (`pip install pillow pytest`) and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/otoboke-ninja-colosseum-en
cd otoboke-ninja-colosseum-en
# copy your dump to: rom/Otoboke Ninja Colosseum (Japan).sfc
#   (1048576 bytes, CRC32 ADE02A40, MD5 bdd633e89898384c840efbb847af63cd,
#   SHA-1 3c11d009a98f659241698e9b01d3b0429137f5e0; the build refuses any other dump, see rom.sha1)
python -X utf8 build.py                                # -> build/otoboke_en.sfc
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Intec's and is included only so
the translation can be checked against it. Otoboke Ninja Colosseum is (c) 1995 Intec Inc. and Mint Co., Ltd.; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
