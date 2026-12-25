-- String viewer: show any script string in the game's own dialogue box. Loaded after warp.lua:
--   python -X utf8 tools/debug/strings.py work/qa/view/list.txt 9:0x... 28
--   emu.py rom/x.cue --out work/qa/view --script tools/debug/warp.lua --script tools/debug/viewer.lua
--     --var "SCENE='B01AX'" --var VIEW=1 --var "LIST=[[work/qa/view/list.txt]]" --frames 30000 --sheet
-- The scene's first dialogue box is run again and again with its lines swapped for the listed strings; each
-- box is shot as box<N>.png and its ids logged ("SHOW <id>"). Stops after the last string.
-- shortcut: dialogue box only (not menus, narration or captions); add their handlers when phase 5 needs them.

local STORE = 0x199fa0 -- EsmMes: a0 = the line's text pointer, about to be stored in EsmMesBuff
local LINE_COUNT = 0x2c619c -- EsmMesBuffIndex
local PSI_SB = 0x2c61fc -- *PsiSb + 4 = the VM's program counter
local BUF, SLOT = 0x01f00000, 0x200 -- unused high RAM, one slot per box line

local list = {}
for line in io.lines(ROOT .. LIST) do
  local id, hex = line:match("^(%S+) (%x+)")
  if id then list[#list + 1] = { id = id, hex = hex } end
end

local at, first, boxes, lastLine = 1, nil, 0, nil
L.on_exec(STORE, function()
  local sb = pcsx2.read32(PSI_SB)
  local pc = pcsx2.read32(sb + 4)
  local index = pcsx2.read32(LINE_COUNT)
  if index == 0 then
    if not first then
      first = pc
    elseif pc ~= first then
      pcsx2.write32(sb + 4, first) -- the next box: run the first one again
    end
  end
  local s = list[at]
  if not s then
    pcsx2.set_reg("a0", pcsx2.read32(sb + 4))
    return
  end
  local where = BUF + index * SLOT
  local n = 0
  for byte in s.hex:gmatch("%x%x") do
    pcsx2.write8(where + n, tonumber(byte, 16))
    n = n + 1
  end
  pcsx2.write16(where + n, 0)
  pcsx2.set_reg("a0", where)
  L.log("SHOW " .. s.id .. " box " .. (boxes + 1))
  at = at + 1
  lastLine = L.frame
end)

L.on_frame(function(n)
  if not lastLine then return end
  local t = n - lastLine
  pcsx2.set_input((t >= 250 and t % 40 < 6) and "circle" or "-")
  if t == 240 then
    boxes = boxes + 1
    L.shot(string.format("box%04d.png", boxes))
    if not list[at] then L.stop() end
  end
end)
