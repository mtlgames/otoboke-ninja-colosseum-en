# Engine: scenes and sprites

## Scene bytes (verified: logged with `tools/debug/modes.lua`, and poking them opens each scene)

`$7E:067E` main mode (dispatch `$80:8B6E`, table `$80:8B7B`), `$067F` step, `$0680` inner step.

| Mode | Code | Scene |
|---|---|---|
| 0, 9 | `$80:8DC6` | INTEC logo (9 = after the credits, then stays there) |
| 1 | `$98:8000` | intro (steps 00-18), title and menu (1D-23) |
| 2 | `$80:8BF6` | controller check (`$4218` device bits); a wrong device goes to mode 10 (read in code, not triggered) |
| 3 | `$80:8BAC` | branch on `$0686`: 0 VS -> 4, 1/2 scenario for 1/2 players -> 5, 3 password -> 7 |
| 4 | `$82:8000` | VS: 0 setup menus, 1 match card, 2-8 match, 9 score sheet (inner 0-5) and winner (inner 6-10), 10 pause, 11 a sound test nothing was seen to call (2-8, 10 and 11 read in code) |
| 5 | `$83:8000` | scenario: 0-4 load, 5 play, 14 pause, 18-23 game over, password and continue |
| 6 | `$81:8B98` | cutscene chosen by `$0728` = 4, 8, 12, 16 |
| 7 | `$81:870F` | password entry |
| 8 | `$98:A7E3` | ending, end card, credits |
| 10 | `$80:8C37` | controller warning |

- `$0728` = stage number. `$1252-$1257` = the six password symbols (faces, no letters).
- To warp: from a state in play, write mode, step 0, inner step 0 and `$0728` in one frame:
  `--script tools/debug/modes.lua --var "FORCE='0x67E=6,0x67F=0,0x680=0,0x728=12'"`. Steps that reload their own
  graphics can be forced directly (`0x67F=18` in the scenario = game over; `0x67F=9,0x680=6` in a VS match = winner).
  Forcing mode 7 at inner steps 3-5 shows garbage: they expect step 0 first.
- A scenario stage left idle does not end within 16000 frames (6:00 on the clock), so use the warp for game over.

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
