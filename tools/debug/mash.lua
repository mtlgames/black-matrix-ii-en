-- Presses circle every 40 frames (--var "MASH_KEYS={'start'}": those keys in turn). Loaded last by force.py --mash.
local keys, k = MASH_KEYS or { "circle" }, 0
L.on_frame(function(n)
  if n % 40 == 0 then k = k % #keys + 1 end
  if k > 0 and n % 40 < 6 then pcsx2.set_input(keys[k]) end
end)
