-- Battle cards: script 313 without its camp menu, showing the card of any battle.
-- After warp.lua with SCENE='script:313:battle:<wait>' and VIEW=1. TITLE = battle number (image BATTLE/51+TITLE),
-- COND = 0-3, the victory condition. Shoots card_<TITLE>_<COND>.png every few frames of the card, then stops.
local LOADED, PSI_EX, DSP = 0x19e294, 0x2c6200, 0x1eea90
L.on_exec(LOADED, function()
  local base = pcsx2.read32(pcsx2.read32(PSI_EX) + 4)
  for at = base, base + 0x200, 2 do
    if pcsx2.read16(at) == 0x0a and pcsx2.read16(at + 2) == 0x28 then -- SsmStage -> SsmCompelClear
      pcsx2.write16(at + 2, 0x24)
      return
    end
  end
end)
local seen
L.on_exec(DSP, function()
  pcsx2.set_reg("a0", TITLE)
  pcsx2.set_reg("a1", COND or 0)
  if not seen then L.log(string.format("CARD frame %d chapter arg %d", L.frame, pcsx2.get_reg("a2"))) end
  seen = L.frame
end)
L.on_frame(function(n)
  if not seen then return end
  local t = n - seen
  if t > 0 and t % (CARD_STEP or 20) == 0 then L.shot(string.format("card_%02d_%d_%03d.png", TITLE, COND or 0, t)) end
  if t >= (CARD_LAST or 400) then L.stop() end
end)
