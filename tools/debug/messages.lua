-- Shows any message of the EXE in the game's own message box: from a state in the item list with the cursor on an equipped
-- item (circle opens "An item that is equipped cannot be thrown away."), every opened box shows the next page of
-- PAGES = { {line address, ...}, ... }. Shoots msg_NNN.png and logs its TEXT addresses; stops after the last page.
local OPEN, STATE, PAGE = 0x1d9df0, 0x377448, 0x01f00000 -- OnMessageBox(lines), MboxData+8, unused RAM
local page, shown = 1, 0
L.on_exec(OPEN, function()
  local lines = PAGES[page]
  if not lines then return end
  for i = 1, 4 do pcsx2.write32(PAGE + 4 * i - 4, lines[i] or 0) end
  pcsx2.set_reg("a0", PAGE)
end)
L.on_frame(function(n)
  local up = pcsx2.read32(STATE) == 2 -- the box is open and waits for a button
  shown = up and shown + 1 or 0
  if shown == 12 then
    L.shot(string.format("msg_%03d.png", page))
    for _, at in ipairs(PAGES[page]) do L.log(string.format("TEXT %x", at)) end
    page = page + 1
    if not PAGES[page] then L.stop() end
  end
  pcsx2.set_input((shown > 13 or not up) and n % 12 < 4 and "circle" or "-")
end)
