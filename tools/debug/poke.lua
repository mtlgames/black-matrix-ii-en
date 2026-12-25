-- Reach text that needs a long playthrough, from any state (walk.py --script tools/debug/poke.lua --var "NAME=value"):
--   BLOOD=500    fills the blood counter, so camp_blood can feed a weapon
--   POWER=1..6   the next feeding in camp_blood powers the weapon up: message N of CultMain
--   ACCESSORY=0..23 the first item of the inventory becomes that accessory (10 has a description)
--   REPORT=0..9 the next battle question or report (BtlMesChk, e.g. asked when leaving a menu) shows number N instead:
--                0-3 the four questions, 4-9 item found, level up, skill unlocks; ASK=frame brings it up in a unit's turn
--   LOSE=frame  at that frame (a unit's turn in a battle) the game over screen starts
--   WORLD=N     world map (from before it loads): every place is open, and the cursor picks each in turn, N frames apart (200)
--   SLOTS=1     the save screen asks which memory card slot, as with two cards
--   TITLES=N    the title strip of "Move" in a battle reads Deployment, Special, ZOC Display, Change Stance, N frames each
--   AILMENTS=N  every unit of the battle has two ailments, the next two every N frames (7 pairs)
--   SAVES=1     the files of the save list read, in turn: chapter and battle 0-9, World Map, Clear
--   WARNING=0x46, 0x50, 0x5a, 0x6e the boot's memory card check (script op 0a/1f) shows its warning screen 1-4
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
if LOSE then
  L.on_frame(function(n)
    if n ~= LOSE then return end
    pcsx2.write16(pcsx2.read32(0x2c645c) + 2, 0x14) -- BtlSys: BtlEnd at its game over step
    pcsx2.write32(0x2b28e8, 0x19cc70) -- BsmCodeFunc: the script's BsmBtlMain now runs BsmBtlEnd
  end)
end
if WORLD then
  local first
  L.on_frame(function()
    for i = 0, 15 do pcsx2.write32(0x2f3d10 + 0x1770 + 4 * i, 1) end -- PsiFlag: the place is open
    if not first then return end
    local t = (L.frame - first) % WORLD
    pcsx2.set_input(t >= 20 and t < 26 and "circle" or t >= WORLD - 60 and t < WORLD - 54 and "cross" or "-")
  end)
  L.on_exec(0x1df1a0, function() -- wmapSelectPoint(cursor x, y); WmapPntDat: 20 bytes a place, +8 x, +12 y
    first = first or L.frame
    local place = 0x2b5bb0 + 20 * ((L.frame - first) // WORLD % 16)
    pcsx2.set_reg("a0", pcsx2.read32(place + 8) + 12)
    pcsx2.set_reg("a1", pcsx2.read32(place + 12) + 12)
  end)
end
if SLOTS then
  L.on_exec(0x1b61c4, function() pcsx2.write32(0x35f224, 0xffffffff) end) -- SaloSaveMain: McardCheckPort found two cards
end
if TITLES then -- BtlActMes00, 03, 06, 07 in turn for BtlActMes01 ("Move")
  L.on_frame(function(n) pcsx2.write32(0x2c5ca8, ({ 0x2c1a00, 0x2c1a20, 0x2c1a40, 0x2c1a50 })[n // TITLES % 4 + 1]) end)
end
if AILMENTS then
  L.on_frame(function(n) -- BtlUnt: 68 bytes a unit, from +0x24 pairs of effect flag (0x10 .. 0x20000) and turns left
    for unit = 0, 19 do
      pcsx2.write32(0x3787d0 + 52 * unit + 0x28, 0x30 << n // AILMENTS * 2 % 14) -- BtlChr: all effects of the unit
      for i = 0, 1 do
        pcsx2.write32(0x2ce1a0 + 68 * unit + 0x24 + 8 * i, 0x10 << (n // AILMENTS * 2 + i) % 14)
        pcsx2.write16(0x2ce1a0 + 68 * unit + 0x28 + 8 * i, 3)
      end
    end
  end)
end
if SAVES then
  local i = -1
  L.on_exec(0x1b1e10, function() -- saloMakeSavePointName(save header): +0x18 place, +0x34 chapter, +0x38 battle
    local at = pcsx2.get_reg("a0") & 0x1ffffff
    i = (i + 1) % 12
    pcsx2.write32(at + 0x18, i < 10 and 1 or i == 10 and 0 or 3)
    pcsx2.write32(at + 0x34, math.min(i, 9))
    pcsx2.write32(at + 0x38, math.min(i, 9))
  end)
end
if WARNING then
  local done
  L.on_exec(0x1ac510, function() -- McardCheckBoot: McardData's step 0x46, 0x50, 0x5a, 0x6e shows one of the four warnings
    if not done then pcsx2.write32(0x35cdd0, WARNING); done = true end
  end)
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
  L.on_frame(function(n)
    if n == ASK then pcsx2.write16(pcsx2.read32(0x2c645c) + 2, 0x1450) end -- BtlSys: BtlMain's step that asks
  end)
end
