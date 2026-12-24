# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-23 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). Owner's harness answer. |
| D2 | 2026-12-23 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. Owner's harness answer. |
| D3 | 2026-12-23 | Credits | stay Japanese, translate | English. Owner's harness answer. |
| D4 | 2026-12-23 | Abbreviations | engine work first (default), abbreviate | Engine work first. Skill default, the owner was not asked. |
| D5 | 2026-12-23 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the Japanese logo only if no official English version exists. Owner's harness answer. |
| D6 | 2026-12-23 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through checkpoints. Owner's harness answer. |
| D7 | 2026-12-23 | Existing saves / savestates | user's saves, none | None provided; build the debug tool as usual. Owner's harness answer. |
| D8 | 2026-12-23 | Review agent | this agent, other | claude:claude-opus-5-6:high (harness setting, wins over any other entry), run through `scripts/review_agent.py`. |
| D9 | 2026-12-23 | Publishing | agent publishes, owner publishes | Never run `gh release create` or change the repo's visibility; the run ends at a built and verified release zip. Owner's harness answer. |
| D10 | 2026-12-23 | Title logo and its wallpaper copy | keep Japanese, redraw | Keep: D5 keeps the Japanese logo when no official English one exists, and recon found none. The phase 1 note "D5: redraw" misread it. Agent's reading of D5; the owner was not asked. |
| D11 | 2026-12-23 | Fonts for drawn labels | Lilita One, Knewave, Bangers (all OFL) | Lilita One for menus, titles and banners (upright and thick like the original kanji, legible at 12 px); Knewave (brush) for sound effects and the end card; Bangers for the scroll. Agent's call. |
| D12 | 2026-12-23 | Brush mark 吽 in the floor emblem of the last arena (boss 17) | keep, redraw as HUM/UN | Keep. It is a mantra syllable (the closing half of 阿吽) as scenery in a magic circle, half under the pillars; it has no English word and tells the player nothing, unlike 悪 (EVIL) on the helmets, which is a plot clue. Agent's call on the review agent's reading (about 85% sure of the character); the owner was not asked. |
| D13 | 2026-12-23 | The 7 to 9 px marks on the thief's helmet in three far shots (cave in the intro, crouching and falling in the ending) | keep, redraw as EVIL | Keep. They stand for the same kanji, but are tilted scribbles nobody can read in either language; four letters need 13 px. The three close shots read EVIL. Agent's call. |
| D14 | 2026-12-24 | Publishing v1.0 | owner publishes (D9), agent publishes | Agent publishes: the owner played the build, said "all good" and asked for it. Overrides D9 for v1.0 only; a later release needs the owner's word again. |
