-- Shows unit names in the camp's unit list: from the fullest camp (stress.lua), goes to UNIT LIST, then for each page of
-- PAGES = { { {byte, ...}, ... }, ... } gives the first units the page's names and opens the list, which draws them once.
-- Shoots names_NNN.png and logs "NAME <page> <row>" for each name drawn; stops after the last page.
local UNIT, STRIDE, DRAW, READY, EACH = 0x362592, 0x13c, 0x1aed40, 60, 280
local page = 0
L.on_exec(DRAW, function()
  local at = (pcsx2.get_reg("a0") & 0x1ffffff) - UNIT
  if PAGES[page] and at >= 0 and at % STRIDE == 0 and at // STRIDE < #PAGES[page] then
    L.log(string.format("NAME %d %d", page, at // STRIDE + 1))
  end
end)
L.on_frame(function(n)
  if n < READY then
    return pcsx2.set_input((n >= 10 and n < 14 or n >= 34 and n < 38) and "down" or "-")
  end
  local t = (n - READY) % EACH
  if t == 0 then
    page = page + 1
    if not PAGES[page] then return L.stop() end
    for row, name in ipairs(PAGES[page]) do
      for i = 1, 16 do pcsx2.write8(UNIT + STRIDE * (row - 1) + i - 1, name[i] or 0) end
    end
  end
  if t == 170 then L.shot(string.format("names_%03d.png", page)) end
  pcsx2.set_input(t >= 4 and t < 10 and "circle" or t >= 180 and t < 186 and "cross" or "-")
end)
