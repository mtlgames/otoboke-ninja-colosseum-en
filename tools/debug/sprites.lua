-- Log each metasprite list the game draws ($81:83E9/$83ED; pointer in $06-$08, x in $00, y in $03), once per pointer:
-- finds the list behind a sprite-drawn label (docs/re/engine.md).
--   python -X utf8 tools/skill.py emu.py ROM --out D --state-in S --script tools/debug/sprites.lua
local mem = emu.memType.snesMemory
local seen = {}
L.on_exec(0x8183ED, 0x8183ED, function()
  local function b(a) return emu.read(a, mem) end
  local p = b(8) << 16 | b(7) << 8 | b(6)
  if seen[p] then return end
  seen[p] = true
  local n, lo, hi, q = 0, 0x1FF, 0, p
  repeat
    local f, t = b(q), b(q + 3) | (b(q + 4) & 1) << 8
    n, lo, hi, q = n + 1, math.min(lo, t), math.max(hi, t), q + 5
  until f & 0x80 ~= 0 or n >= 128
  L.log(string.format("f%d mode %02X/%02X/%02X list %06X n=%d tiles %03X-%03X at %d,%d", L.frame, b(0x7E067E),
    b(0x7E067F), b(0x7E0680), p, n, lo, hi, b(0) | b(1) << 8, b(3) | b(4) << 8))
end)
