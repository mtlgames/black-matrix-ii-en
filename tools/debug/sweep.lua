-- Text sweep: every text box of every script through the game's own window code. Run by tools/debug/sweep.py, after
-- warp.lua (SCENE='B01AX', VIEW=1). From the warp on, each script the game loads is replaced in RAM by the next blob of
-- BLOBS (straight-line scripts of text ops that end by loading a script again).
-- A box that has stood still is shot as <blob>_<pc>.png and logged ("BOX <blob> <pc>"), then circle is pressed.

local LOADED = 0x19e294        -- PsiChange: the new script is in memory
local TARGET = 0x2f5d10        -- PsiRegister: the script number it loaded
local SPEED = 0x2f5d2c         -- PsiRegister+0x1c: message speed, 4 = at once
local PSI_SB, PSI_EX = 0x2c61fc, 0x2c6200
local STEP = 0x2c61e4          -- EsmCodeStep
local WAITS = { [0x1998d0] = 14, [0x199320] = 24, [0x194e50] = 24, [0x194560] = 40 } -- message, choice, caption, narration

local blobs = {}
do
  local f = assert(io.open(ROOT .. BLOBS, "rb"))
  while true do
    local head = f:read(4)
    if not head then break end
    blobs[#blobs + 1] = f:read((string.unpack("<I4", head)))
  end
  f:close()
end

local blob, base = 0, 0
L.on_exec(LOADED, function()
  if pcsx2.read32(TARGET) ~= 29 then return end
  blob = blob + 1
  local data = blobs[blob]
  if not data then
    L.log("SWEEP_DONE")
    L.stop()
    return
  end
  base = pcsx2.read32(pcsx2.read32(PSI_EX) + 4)
  for i = 1, #data, 4 do pcsx2.write32(base + i - 1, (string.unpack("<I4", data, i))) end
  pcsx2.write32(SPEED, 4)
end)

local wait, pc
for addr, frames in pairs(WAITS) do
  L.on_exec(addr, function() -- read here: after the frame PsiSb points at the last VM slot
    wait, pc = frames, pcsx2.read32(pcsx2.read32(PSI_SB) + 4) - base
  end)
end

local at, still, idle = nil, 0, 0
L.on_frame(function(n)
  if blob == 0 or blob > #blobs then return end
  local key = "-"
  if wait then
    local now = pc * 16 + pcsx2.read32(STEP)
    if now ~= at then at, still = now, 0 else still = still + 1 end
    if still == wait then
      local name = string.format("%03d_%05x", blob, pc)
      L.shot(name .. ".png")
      L.log("BOX " .. name)
    end
    local t = still - wait - 1
    if t >= 0 and t % 40 < 3 then key = "circle" end
    idle = 0
  else
    idle = idle + 1
    if idle == (IDLE or 1200) then
      L.log(string.format("STUCK blob %d after pc %05x", blob, pc or 0))
      L.stop()
    end
  end
  wait = nil
  pcsx2.set_input(key)
end)
