# Engine: scenes and sprites

## Scene bytes (verified: logged with `tools/debug/modes.lua`, and poking them opens each scene)

`$7E:067E` main mode (dispatch `$80:8B6E`, table `$80:8B7B`), `$067F` step, `$0680` inner step.

| Mode | Code | Scene |
|---|---|---|
| 0, 9 | `$80:8DC6` | INTEC logo (9 = after the credits, then stays there) |
| 1 | `$98:8000` | intro (steps 00-18), title and menu (1D-23) |
| 2 | `$80:8BF6` | controller check (`$4218` device bits); a wrong device goes to mode 10 (read in code, not triggered) |
| 3 | `$80:8BAC` | branch on `$0686`: 0 VS -> 4, 1/2 scenario for 1/2 players -> 5, 3 password -> 7 |
| 4 | `$82:8000` | VS: 0 setup menus, 1 match card, 2-8 match, 9 score sheet (inner 0-5) and winner (inner 6-10), 10 pause, 11 a sound test that draws nothing and that nothing was seen to call (2, 3, 5-8 and 11 read in code) |
| 5 | `$83:8000` | scenario: 0-4 load, 5 play, 6 stage clear, 7-8 load a boss, 9 boss fight, 14 pause, 15 to the ending, 16 cutscene, 17 next stage, 18-22 game over, password and continue |
| 6 | `$81:8B98` | cutscene chosen by `$0728` = 4, 8, 12, 16 |
| 7 | `$81:870F` | password entry |
| 8 | `$98:A7E3` | ending, end card, credits |
| 10 | `$80:8C37` | controller warning |

- To reach any of them use `tools/debug/warp.lua` (scenes in `tools/debug/scenes.tsv`); `modes.lua` logs the bytes of a
  run or pokes them once (`FORCE`). Rules the warps follow, all **verified** on screen:
  - Cutscenes and the ending don't reset the colour math: forced straight from the title they come out tinted. Enter
    the ending from scenario step 2 (step 0 has reset the PPU): step 15. Enter a cutscene (step 16) from its boss (step
    9): from step 2, stale tiles drew a light line every 8 pixels over the scroll scene of stage 8, on the original too.
  - A boss (step 7, played in step 9) reuses the tiles of the stage before it: load that stage, then run stage clear
    (step 6). Boss 17 follows cutscene 16 directly.
  - Forcing mode 7 at inner steps 3-5 shows garbage: they expect step 0 first.
- Going from the logo to mode 1 step 0 is safe from mode 0 step 2 on: the title then matches the normal boot pixel for
  pixel.

## Game variables (verified by the warps)

| Address | Meaning |
|---|---|
| `$0728` | stage. Scenario stages 0-2 and 4-15 (3 is skipped at `$83:830B`), bosses 4, 8, 12, 16, 17; 4, 8 and 12 are a boss first, then its cutscene, then a normal stage; 16 goes boss, cutscene, boss 17, ending. VS: 0-7 = the match stage |
| `$0CEE` | VS: number of players 2-4. Scenario: 0 = one player, 4 = two |
| `$13BE`, `$13BA+p` | VS: matches to win, matches won by player p |
| `$077E+p` | character (0-3) of player p in VS |
| `$0742+p` | player state: 0 alive, 2 stunned, 4 dying, FF out (scenario: `$0742+2p`) |
| `$074C+p` | dying: VS counts up by 4 to FC, scenario down to 0 (`$074C+2p`); at 0 with lives left the player respawns |
| `$0CF0` | scenario: lives left; VS: players left |
| `$13D7` | scenario: step timer (stage clear ends at F8) |
| `$0723-$0726` | the clock: `$0724` minutes, `$0725` seconds, `$0726` frames (**verified**: 0 and 3 poked give TIME UP, already English) |
| `$0686-$068B` | password entry, six digits 0-3, left to right (stage bits, players, parity: `$83:BA69`); `$1252-$1257` hold the drawn faces |

## Sprites (verified: `tools/debug/sprites.lua` logs the lists on each screen)

- Draw routine `$81:83ED` (`$83E9` clears the counters first): pointer `$06-$08`, x `$00`, y `$03`, OAM shadow `$1DE0`.
- List entry, 5 bytes: flags (bit 0 = size, bit 7 = last), dx, dy (signed), tile low, attributes (`vhoopppN`).
- Label lists: title `$98:A1B3` table (A564 logo, A6A5 Push Start and copyright, A70F menu, A7DD cursor); VS setup
  immediates `$92:C069/C0BA/C10B/C1CC/C25A` in bank `$82` code; match card `$92:C31F`; winner table `$92:C4B4`;
  game over and password table `$92:C70E`.
- Wider English labels need new lists: put them in an expansion bank and patch the pointer plus its bank byte, or keep
  the tile layout and redraw inside it.

## Main loop and video

- Reset `$80:8000`, NMI `$80:8058` (scroll shadows `$066D-$067C`, OAM DMA from `$1DE0`, palette DMA from `$0240`,
  tilemap DMA queue `$0648-$0650`). Per-frame: `$80:8B6E`.
- Sound: `$9C:CFEA` and `$9C:C842` start a track or effect (A = id).
- Jump-table helper `$81:83C3`: `LDA index : JSL $8183C3` followed by 3-byte targets.
