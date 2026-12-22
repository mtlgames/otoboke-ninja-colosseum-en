-- Debug warp: from a cold boot to any scene or caption by name (scene list and flags: scenes.tsv; RAM: docs/re/engine.md).
--   python -X utf8 tools/skill.py emu.py build/otoboke_en.sfc --out work/qa/warp --script tools/debug/warp.lua
--     --var "SCENE='stage5'" --frames 4000 --smoke
-- The run stops by itself once the scene has settled; --var STAY=1 plays on to --frames, --var TRACE=1 logs scene bytes,
-- --var TAKE=n --var EVERY=m takes n shots m frames apart from there and then stops (tools/tour.py),
-- --var TAP=n presses A every n frames meanwhile.
-- "TEXT <address>" lines name each caption entry drawn and each block unpacked, for textcover.py (build/strings.tsv).
-- A scene is a list of steps, each run once its condition holds: at = prefix of "main/step/inner" ($7E:067E-0680, hex),
-- cap = "table/entry" of a caption the game has just drawn; wait = frames the condition must hold (after a cap: frames
-- since it was drawn); then poke = RAM writes, press = buttons.
local mem = emu.memType.snesWorkRam
local function peek(a) return emu.read(a, mem) end
local function mode() return string.format("%02X/%02X/%02X", peek(0x67E), peek(0x67F), peek(0x680)) end

-- Caption draw routines, A = table entry: the game's only "text boxes" (docs/re/text.md).
local drawn, shown = {}, {}
local function text(a)
  if not shown[a] then shown[a] = true; L.log(string.format("TEXT %06X", a)) end
end
for tbl, t in pairs({ ["98"] = { 0x9885BB, 0x988648, 4 }, ["81"] = { 0x81A65C, 0x81A6A8, 5 } }) do
  L.on_exec(t[1], t[1], function()
    local n = emu.getState()["cpu.a"] & 0xFF
    drawn[string.format("%s/%d", tbl, n)] = true
    text(t[2] + t[3] * n)
  end)
end
for _, pc in ipairs({ 0x81860A, 0x8184F6 }) do  -- the two unpack routines: A = bank, X = address (docs/re/compression.md)
  L.on_exec(pc, pc, function()
    local s = emu.getState()
    text((s["cpu.a"] & 0xFF) << 16 | s["cpu.x"])
  end)
end

local function join(...)
  local t = {}
  for _, l in ipairs({ ... }) do for _, s in ipairs(l) do t[#t + 1] = s end end
  return t
end
local function go(main, step, inner, more)
  local p = { [0x67E] = main, [0x67F] = step, [0x680] = inner }
  for a, v in pairs(more or {}) do p[a] = v end
  return p
end

-- 00/02 is past the sound upload: skip the logo and start the intro there; Start skips the intro
local TITLE = { { at = "00/02", poke = go(1, 0, 0) }, { at = "01/01", press = "start" }, { at = "01/1D", wait = 20 } }
local MENU = join(TITLE, { { press = "start" }, { at = "01/1F", wait = 30 } })
local function menu(n)  -- pick line n of the title menu
  local t = {}
  for _ = 1, n do t[#t + 1] = { wait = 12, press = "down" } end
  return join(MENU, t, { { wait = 12, press = "a" } })
end
local VS, ONE, TWO, PASS = menu(0), menu(1), menu(2), menu(3)
local PLAYERS = join(VS, { { at = "04/00/02", wait = 30 } })
local ROUNDS = join(PLAYERS, { { press = "a" }, { at = "04/00/04", wait = 30 } })
local CHARS = join(ROUNDS, { { press = "a" }, { at = "04/00/06", wait = 30 } })
local function up(n)
  local t = {}
  for _ = 1, n do t[#t + 1] = { press = "up" }; t[#t + 1] = { wait = 20 } end
  return t
end

-- VS match without its menus: players, matches to win, stage, character of player 1 (the others follow in order)
local function vs(players, rounds, stage, char)
  local p = go(4, 1, 0, { [0xCEE] = players, [0x13BE] = rounds, [0x728] = stage })
  for i = 0, 3 do p[0x77E + i], p[0x117B + i] = ((char or 0) + i) % 4, 0 end
  return join(PLAYERS, { { poke = p } })
end
-- From the scenario's own set-up (05/02 = PPU and players initialised) into one of its steps
local function scenario(menuSteps, step, stage) return join(menuSteps, { { at = "05/02", poke = go(5, step, 0, { [0x728] = stage }) } }) end
-- a boss uses the tiles of the stage before it: load that one, then run the stage-clear step to its end ($13D7 = timer)
local BEFORE = { [4] = 2, [8] = 7, [12] = 11, [16] = 15 }
local function boss(n)
  return join(scenario(ONE, 2, BEFORE[n]), { { at = "05/05", wait = 30, poke = go(5, 6, 0, { [0x13D7] = 0xE0 }) },
    { at = "05/09", wait = 60 } })
end
-- a cutscene from its boss, as in the game: straight from the set-up, stripes of stale tiles cover the one of stage 8
local function cut(n) return join(boss(n), { { poke = go(5, 0x10, 0) } }) end
local ENDING = scenario(ONE, 0x0F, 17)

-- Player states: 0 alive, 2 stunned, 4 dying, FF out. VS keeps them 1 byte apart, the scenario 2.
local function vsKill(...)
  local t = {}
  for _, p in ipairs({ ... }) do t[0x742 + p], t[0x747 + p], t[0x74C + p], t[0x73D + p] = 4, 2, 0, 0x15 end
  return t
end
local function kill(p)  -- $0CF0 = lives left: 0 = no respawn; $074C = frames until out
  return { [0xCF0] = 0, [0x742 + p * 2] = 4, [0x74C + p * 2] = 60 }
end

local SCENES = {
  logo = { { at = "00/0F" } },
  title = TITLE,
  title_menu = MENU,
  caution = join(TITLE, { { poke = go(10, 0, 0) }, { wait = 60 } }),
  intro_helmet = { { at = "01/07", wait = 115 } },
  intro_pfft = { { at = "01/0C", wait = 15 } },
  vs_players = PLAYERS,
  vs_players_3 = join(PLAYERS, up(1)),
  vs_players_4 = join(PLAYERS, up(2)),
  vs_chars = CHARS,
  vs_stage = join(CHARS, { { press = "a" }, { at = "04/00/08", wait = 30 } }),
  vs_pause = join(vs(2, 1, 0), { { at = "04/04", wait = 60, press = "start" }, { at = "04/0A", wait = 30 } }),
  password = join(PASS, { { at = "07/00/02", wait = 60 } }),
  password_wrong = join(PASS, { { at = "07/00/02", wait = 60, press = "start" }, { at = "07/00/04", wait = 60 } }),
  -- the six symbols for one player, stage 5 (digits at $0686-$068B)
  password_ok = join(PASS, { { at = "07/00/02", wait = 60, poke = { [0x687] = 2, [0x689] = 2 } }, { press = "start" },
    { at = "05/05", wait = 60 } }),
  pause = join(ONE, { { at = "05/05", wait = 60, press = "start" }, { at = "05/0E", wait = 30 } }),
  stage0_2p = join(TWO, { { at = "05/05", wait = 60 } }),
  out_p1 = join(TWO, { { at = "05/05", wait = 60, poke = kill(0) }, { wait = 90 } }),
  out_p2 = join(TWO, { { at = "05/05", wait = 60, poke = kill(1) }, { wait = 90 } }),
  game_over = join(ONE, { { at = "05/05", wait = 60, poke = kill(0) }, { at = "05/16", wait = 60 } }),
  stage16_helmet = join(cut(16), { { at = "05/10/2D", wait = 150 } }),
  ending_boom = join(ENDING, { { at = "08/04", wait = 60 } }),
  ending_end = join(ENDING, { { at = "08/12", wait = 60 } }),
  credits = join(ENDING, { { at = "08/16", wait = 1000 } }),
  credits_logo = join(ENDING, { { at = "09/0F" } }),
  -- played out from here on, for the screens between scenes (flows.tsv)
  flow_intro = { { at = "00/02", poke = go(1, 0, 0) } },
  flow_ending = ENDING,
  flow_match = join(vs(4, 1, 0), { { at = "04/04", wait = 60, poke = vsKill(1, 2, 3) } }),
  flow_round = join(vs(4, 2, 0), { { at = "04/04", wait = 60, poke = vsKill(1, 2, 3) } }),
  flow_time_vs = join(vs(4, 1, 0), { { at = "04/04", wait = 60, poke = { [0x724] = 0, [0x725] = 3 } } }),  -- clock: 3 seconds left
  flow_time = join(ONE, { { at = "05/05", wait = 60, poke = { [0x724] = 0, [0x725] = 3 } } }),
  flow_clear = join(ONE, { { at = "05/05", wait = 60, poke = go(5, 6, 0) } }),
  flow_game_over = join(ONE, { { at = "05/05", wait = 60, poke = kill(0) }, { at = "05/16", wait = 120, press = "a" } }),
}
for _, n in ipairs({ 4, 8, 12, 16 }) do SCENES["flow_cut" .. n] = cut(n) end
for _, n in ipairs({ 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 }) do  -- the game skips stage 3
  SCENES["stage" .. n] = join(scenario(ONE, 2, n), { { at = "05/05", wait = 60 } })
end
for n in pairs(BEFORE) do SCENES["boss" .. n] = boss(n) end
SCENES.boss17 = join(cut(16), { { at = "05/09", wait = 60 } })  -- follows the cutscene directly
for n = 1, 5 do
  SCENES["vs_rounds_" .. n] = join(ROUNDS, up(n - 1))
  SCENES["vs_card_" .. n] = join(vs(4, n, 0), { { at = "04/01/02", wait = 60 } })
  SCENES["vs_score_" .. n] = join(vs(4, n, 0), { { at = "04/04", wait = 30, poke = go(4, 9, 0) }, { at = "04/09/02", wait = 60 } })
end
for n = 0, 7 do
  SCENES["vs_out_a" .. n] = join(vs(4, 1, n), { { at = "04/04", wait = 60, poke = vsKill(0, 1) }, { wait = 90 } })
  SCENES["vs_out_b" .. n] = join(vs(4, 1, n), { { at = "04/04", wait = 60, poke = vsKill(2, 3) }, { wait = 90 } })
end
for n = 0, 3 do
  local p = go(4, 9, 6, { [0x742] = 0, [0x743] = 0xFF, [0x744] = 0xFF, [0x745] = 0xFF })
  SCENES["vs_winner_" .. n] = join(vs(4, 1, 0, n), { { at = "04/04", wait = 30, poke = p }, { at = "04/09/09", wait = 60 } })
end
local function captions(host, tbl, first, last, wait)
  for n = first, last do
    SCENES[string.format("cap%s_%02d", tbl, n)] = join(host, { { cap = tbl .. "/" .. n, wait = wait or 30 } })
  end
end
captions({}, "98", 1, 6)
captions({}, "98", 3, 4, 150)  -- after the white flash they are drawn in
captions(cut(4), "81", 0, 1)
captions(cut(8), "81", 2, 6)
captions(cut(12), "81", 7, 11)
captions(cut(16), "81", 12, 13)
captions(ENDING, "98", 8, 15)

local steps = SCENE and (SCENES[SCENE] or error("warp.lua: no scene " .. tostring(SCENE))) or {}
local i, held, seen, last, arrived = 1, 0, {}, nil, nil
L.on_frame(function(n)
  if TRACE and mode() ~= last then last = mode(); L.log("f" .. n .. " " .. last) end
  for c in pairs(drawn) do
    if TRACE and not seen[c] then L.log("f" .. n .. " caption " .. c) end
    seen[c], drawn[c] = seen[c] or n, nil
  end
  if TAKE and arrived and (n - arrived) % EVERY == 0 then
    L.shot(string.format("f%06d.png", n - arrived))
    if n - arrived >= EVERY * (TAKE - 1) then arrived = nil; L.stop() end
  end
  if TAP and arrived and n > arrived and (n - arrived) % TAP == 0 then L.press("a", 4) end
  local s = steps[i]
  if not s then return end
  if s.cap then held = seen[s.cap] and n - seen[s.cap] or 0
  else held = (not s.at or mode():find(s.at, 1, true) == 1) and held + 1 or 0 end
  if held <= (s.wait or 0) then return end
  for a, v in pairs(s.poke or {}) do emu.write(a, v, mem) end
  if s.press then L.press(s.press, 4) end
  i, held = i + 1, 0
  if steps[i] then return end
  L.log("WARP " .. SCENE .. " frame " .. n)
  if SCENE_FLAG then L.log((peek(SCENE_FLAG & 0x1FFFF) == SCENE_VAL and "SCENE_OK " or "SCENE_FAIL ") .. SCENE .. " frame " .. n) end
  if TAKE then arrived = n + 1 elseif not STAY then L.stop() end
end)
