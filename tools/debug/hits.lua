-- Probe: log the first frame each screen handler runs after the redirect.
local H = {
  mes = 0x1998d0, narr = 0x194730, caption = 0x194e50, sel = 0x199320, name = 0x19a380,
  battle = 0x19ccc0, makeup = 0x192d10, stage = 0x192d80, wmap = 0x1dfec0, credit = 0x19b6e0, title = 0x19b7a0,
}
local seen = {}
for k, a in pairs(H) do
  L.on_exec(a, function()
    if not seen[k] then
      seen[k] = true
      L.log("hit " .. k .. " f" .. L.frame)
    end
  end)
end
