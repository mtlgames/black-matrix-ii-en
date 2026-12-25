-- Make a game-written save: after warp.lua reaches SCENE='camp_save', confirm the prompts (format, slot, yes)
-- until the card is written. Run with --var VIEW=1 so warp.lua doesn't stop the run; the card is OUT/memcard1.ps2.
--   emu.py rom --out work/qa/mksave --script tools/debug/warp.lua --script tools/debug/mksave.lua
--     --var "SCENE='camp_save'" --var VIEW=1 --frames 9000 --shot-every 100
local up
L.on_exec(0x192d80, function() up = up or L.frame end) -- SsmStage: the camp menu
-- {frames to wait, key}: after warp.lua's menu presses. PRESSES overrides it while mapping the prompts.
local presses = PRESSES or { { 850, "circle" }, { 200, "up" }, { 60, "circle" }, { 600, "circle" },
  { 300, "circle" }, { 300, "up" }, { 60, "circle" }, { 900, "circle" }, { 300, "circle" } }
local i, due = 1, nil
L.on_frame(function(n)
  if not up or not presses[i] then return end
  due = due or up + presses[i][1]
  if n >= due then
    pcsx2.set_input(presses[i][2])
    if n >= due + 5 then
      i = i + 1
      due = presses[i] and n + presses[i][1]
    end
  end
end)
