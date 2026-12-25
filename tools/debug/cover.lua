-- English build: logs "TEXT <address>" the first time a string of the EXE or of a data table is drawn (drawText,
-- asm/text.asm), for the skill's textcover.py. Text the game copies before drawing (names inside a sentence) is matched
-- by its bytes against COPIES, a file of "<address> <hex bytes>" lines.
local DRAW, FROM, TO = 0x1aed40, 0x2b5a00, 0x378000
local seen, copies = {}, {}
if COPIES then
  for line in io.lines(COPIES) do
    local at, hex = line:match("^(%x+) (%x+)")
    copies[#copies + 1] = { at = at, hex = hex }
  end
end
L.on_exec(DRAW, function()
  local at = pcsx2.get_reg("a0") & 0x1ffffff
  if at >= FROM and at < TO then
    if not seen[at] then
      seen[at] = true
      L.log(string.format("TEXT %x", at))
    end
    return
  end
  if #copies == 0 then return end
  local t = {}
  for i = 0, 63 do
    local b = pcsx2.read8(at + i)
    if i % 2 == 0 and b == 0 then break end
    t[#t + 1] = string.format("%02x", b)
  end
  local text = table.concat(t)
  if seen[text] then return end
  seen[text] = true
  for _, c in ipairs(copies) do
    if text:find(c.hex, 1, true) then L.log("TEXT " .. c.at) end
  end
end)
