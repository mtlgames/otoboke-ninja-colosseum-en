-- Playtest cheat for play.py (--script tools/debug/cheat.lua on the new session): lives never run out in the scenario, and
-- SELECT wins what is being played: clears a stage, beats a boss (its cutscene or the ending follows), knocks out players
-- 2-4 in a VS match. RAM and steps: docs/re/engine.md. --var LIVES=0 leaves the lives alone (to see the game over).
local mem = emu.memType.snesWorkRam
local function peek(a) return emu.read(a, mem) end
local function poke(t) for a, v in pairs(t) do emu.write(a, v, mem) end end
local function step(n) poke({ [0x67F] = n, [0x680] = 0 }) end

local was = false
L.on_frame(function(n)
  local main, now = peek(0x67E), peek(0x67F)
  if main == 5 and (now == 5 or now == 9) and LIVES ~= 0 then emu.write(0xCF0, 3, mem) end
  local select = emu.read(0x4219, emu.memType.snesMemory) & 0x20 ~= 0
  if select and not was then
    if main == 5 and now == 5 then step(6)
    elseif main == 5 and now == 9 then step(peek(0x728) == 17 and 0x0F or 0x10)
    elseif main == 4 and now == 4 then
      for p = 1, peek(0xCEE) - 1 do
        local state = peek(0x742 + p)  -- only who is still in: a second knock-out upsets the count of players left
        if state ~= 4 and state ~= 0xFF then poke({ [0x742 + p] = 4, [0x747 + p] = 2, [0x74C + p] = 0, [0x73D + p] = 0x15 }) end
      end
    end
    L.log(string.format("CHEAT f%d %02X/%02X stage %d", n, main, now, peek(0x728)))
  end
  was = select
end)
