-- Probe: where is script slot 0? (pc offset in the script file, current op words)
L.on_frame(function(n)
  if n % 100 == 0 and n > 2600 then
    local buf, pc = pcsx2.read32(0x2f37f4), pcsx2.read32(0x2f37fc)
    L.log(string.format("pc f%d off=%x op=%04x %04x state=%04x", n, pc - buf, pcsx2.read16(pc),
      pcsx2.read16(pc + 2), pcsx2.read16(0x2f37fa)))
  end
end)
