-- Probe: log script loads (PsiCall/PsiChange/PsiRun); FROM/TO rewrites the first load of script FROM.
local done = false
local function hook(addr, name, reg)
  L.on_exec(addr, function()
    local n = pcsx2.get_reg(reg)
    L.log(name .. " " .. tostring(n) .. " f" .. L.frame)
    if not done and FROM and n == FROM then
      done = true
      pcsx2.set_reg(reg, TO)
      L.log("redirect " .. TO)
    end
  end)
end
hook(0x129650, "boot", "a1") -- main: CdReadDatB(3, a1)
hook(0x19da30, "run", "a1") -- PsiRun(slot, label)
hook(0x19e264, "change", "a1") -- PsiChange: CdReadDat(3, a1)
hook(0x19e13c, "call", "a1") -- PsiCall
