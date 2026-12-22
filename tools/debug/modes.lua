-- Log every change of the game's scene bytes: $067E main mode, $067F/$0680 sub-modes (docs/re/engine.md).
--   python -X utf8 tools/skill.py emu.py ROM --out D --script tools/debug/modes.lua
-- FORCE="0x67E=8,0x67F=0" pokes WRAM bytes once at frame FORCE_AT (default 5).
local mem = emu.memType.snesWorkRam
local last = ""
L.on_frame(function(f)
  if FORCE and f == (FORCE_AT or 5) then
    for a, v in FORCE:gmatch("(%w+)=(%w+)") do emu.write(tonumber(a), tonumber(v), mem) end
  end
  local s = string.format("%02X/%02X/%02X", emu.read(0x67E, mem), emu.read(0x67F, mem), emu.read(0x680, mem))
  if s ~= last then
    last = s
    local t = {}
    for i = 0x681, 0x690 do t[#t + 1] = string.format("%02X", emu.read(i, mem)) end
    L.log(string.format("f%d mode %s  0681: %s", f, s, table.concat(t, " ")))
  end
end)
