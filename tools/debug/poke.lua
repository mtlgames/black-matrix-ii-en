-- Reach text that needs a long playthrough, from any state (walk.py --script tools/debug/poke.lua --var "NAME=value"):
--   BLOOD=500    fills the blood counter, so camp_blood can feed a weapon
--   POWER=1..6   the next feeding in camp_blood powers the weapon up: message N of CultMain
--   ACCESSORY=0..23 the first item of the inventory becomes that accessory (10 has a description)
--   REPORT=0..9 the next battle question or report (BtlMesChk, e.g. asked when leaving a menu) shows number N instead:
--                0-3 the four questions, 4-9 item found, level up, skill unlocks
--   SPELL=0x20.. every skill description is that spell's, with its range lines (statViewCommentWin)
local BLOOD_AT = 0x2f5d18 -- PsiRegister+8
local SPELL_VIEW = 0x2f6090 -- PsiRegister+0x380: description or range, switched with SQUARE
local BTL_MES_CHK = 0x1eccc0
if BLOOD then
  L.on_frame(function() pcsx2.write32(BLOOD_AT, BLOOD) end)
end
if ACCESSORY then
  L.on_frame(function() -- ItemList[0]: +0 type (0x40 accessory), +1 number in its table
    pcsx2.write8(0x369480, 0x40)
    pcsx2.write8(0x369481, ACCESSORY)
  end)
end
if POWER then
  L.on_exec(0x210f6c, function() pcsx2.set_reg("v0", POWER) end) -- CultMain, right after ItemBpInWp
end
if SPELL then
  L.on_exec(0x1bd210, function()
    pcsx2.set_reg("a0", SPELL)
    pcsx2.write32(SPELL_VIEW, 1)
  end)
end
if REPORT then
  L.on_exec(BTL_MES_CHK, function()
    pcsx2.set_reg("a0", REPORT)
    if REPORT > 3 then pcsx2.set_reg("a1", 0x1afef0) end -- the name in the text: the hero's default name
  end)
end
