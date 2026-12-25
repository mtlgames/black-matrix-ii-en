-- Debug warp: cold boot -> NEW GAME -> (mash) -> at the game's own switch to script 29 (first battle's
-- event, chapter setup done) load SCENARIO.DAT entry <id> instead, wait for the scene's handler, stop.
--   emu.py rom/x.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='AS20X'" --frames 9000
--   scene_states.py regen tools/debug/scenes.tsv --rom ... --warp tools/debug/warp.lua --out work/states --frames 9000
-- WARM=1 with --state-in: start from a state of this same build saved a little before the warp (tools/debug/warm.py).
-- SCENE may also be "script:<id>[:<handler>[:<wait>]]": any SCENARIO entry, circle mashed up to its first text box
-- (or the first narr, cap, choice ... box), shot <wait> frames later.
-- Logs SCENE_OK once the scene's handler has run (the proof; the tsv's flag column is unused).

-- EE addresses of the handlers that prove a screen (names from the ELF symbols, tools/elfsym.py)
local HANDLER = {
  mes = 0x1998d0, narr = 0x194730, name = 0x19a380, battle = 0x19ccc0, makeup = 0x192d10,
  stage = 0x192d80, wmap = 0x1dfec0, title = 0x19b7a0, cap = 0x194e50, choice = 0x199320, btlwin = 0x19a5b0,
  credit = 0x19b6e0,
}
local PSI_CHANGE_LOAD = 0x19e264 -- PsiChange's CdReadDat(3, a1): a1 is the SCENARIO entry
-- Boot: START at 1950 opens the title menu, the next START picks NEW GAME, the third NORMAL.

-- name = { id = script, hit = handler, from = script switch to replace (false: none), wait = frames after hit,
--          starts = START presses, keys = presses once the screen is up, mash = keep pressing circle until the shot }
local SCENES = {
  title = { hit = "title", from = false, wait = 200, starts = 1 },
  difficulty = { hit = "title", from = false, wait = 300, starts = 2 },
  load = { hit = "title", from = false, wait = 200, starts = 1, keys = { "down", "circle" } },
  config = { hit = "title", from = false, wait = 200, starts = 1, keys = { "down", "down", "circle" } },
  name_entry = { hit = "name", from = false, wait = 400 },
}
local function add(name, id, hit, wait, keys) SCENES[name] = { id = id, hit = hit, from = 29, wait = wait or 120, keys = keys } end
-- names are the game's own (SceLst); tests/test_recon.py checks name against id
add("WMAP", 5, "wmap", 300)
add("AS20X", 9, "narr", 200)
add("A04BX", 33, "mes")
add("B01AX", 34, "mes")
add("B05AX", 44, "mes")
add("B07AX", 48, "mes")
add("C05AX", 68, "mes")
add("C12AX", 86, "mes")
add("D01AX", 113, "mes")
add("D05HX", 130, "mes")
add("E07AX", 199, "mes")
add("AE01X", 208, "mes")
add("BE01X", 226, "wmap", 300)
add("CE01X", 270, "mes")
add("AB01X", 312, "mes")
add("BR00X", 356, "makeup", 200)
for i = 1, 8 do add("F0" .. i .. "AX", 370 + i, "mes") end
SCENES.battle = { id = 312, hit = "battle", from = 29, wait = 3000, mash = true }
-- the camp menu (BB01X) and each of its entries, top to bottom
local CAMP = { "status", "shop", "units", "items", "blood", "config", "save", "load", "sortie" }
add("camp", 315, "stage", 200)
for i, entry in ipairs(CAMP) do
  local keys = {}
  for _ = 2, i do keys[#keys + 1] = "down" end
  keys[#keys + 1] = "circle"
  add("camp_" .. entry, 315, "stage", 200, keys)
end

local scene = SCENE
-- no SCENE (scene_states.py --sav-cases): touch nothing, only report whether the RAM byte holds SCENE_VAL
if not scene or scene == "" then
  local last
  if SCENE_FLAG then
    L.on_frame(function(n)
      local now = pcsx2.read8(SCENE_FLAG) == SCENE_VAL
      if now ~= last then
        L.log((now and "SCENE_OK - frame " or "SCENE_FAIL - frame ") .. n)
        last = now
      end
    end)
  end
  return
end
if scene:match("^script:%d+") then
  local id, hit, wait = scene:match("^script:(%d+):?(%a*):?(%d*)$")
  SCENES[scene] = { id = tonumber(id), hit = hit ~= "" and hit or "mes", from = 29, wait = tonumber(wait) or 120 }
end
local S = SCENES[scene]
if not S then error("warp.lua: no scene " .. tostring(scene)) end

local redirected, hitAt, ok = S.from == false, nil, false
if S.from then
  L.on_exec(PSI_CHANGE_LOAD, function()
    if not redirected and pcsx2.get_reg("a1") == S.from then
      redirected = true
      pcsx2.set_reg("a1", S.id)
      L.log("WARP " .. scene .. " frame " .. L.frame)
    end
  end)
end
local starts = S.starts or 3
local lastStart = 1950 + (starts - 1) * 306
L.on_exec(HANDLER[S.hit], function()
  -- the title handler runs from the first frame: only count it once the presses are in
  if redirected and not hitAt and (S.hit ~= "title" or L.frame > lastStart) then
    hitAt = L.frame
  end
end)

L.on_frame(function(n)
  local key = "-"
  if hitAt then
    local since = n - hitAt - S.wait
    if S.keys then
      -- one press every 90 frames, then 180 frames for the screen to draw
      local i = math.floor(since / 90) + 1
      if since >= 0 and i <= #S.keys and since % 90 < 6 then key = S.keys[i] end
      since = since - #S.keys * 90 - 180
    end
    if S.mash and since < 0 and n % 40 < 6 then key = "circle" end
    if since >= 0 and not ok and not VIEW then
      ok = true
      L.log("SCENE_OK " .. scene .. " frame " .. n)
      L.stop()
    end
  else
    local t = n - 1950
    if t >= 0 and t < starts * 306 and t % 306 < 6 then
      key = "start"
    elseif starts == 3 and (WARM or n > lastStart + 306) and n % 40 < 6 then
      key = "circle"
    end
  end
  pcsx2.set_input(key)
end)
