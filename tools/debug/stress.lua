-- The fullest camp the game can have, for a force.py spec that adds the party and opens the camp (tour.py builds both).
-- Blood, money and EXP read 9999999 all the time. At frame GIVE, after the units exist:
--   NAMES[i] (byte lists) become the unit names, and each weapon school counts 28 points (two digits beside its name);
--   the bag holds each weapon, armor, accessory and consumable of the game, the weapons with skills 0-53, two each;
--   unit i wears weapon WEAPONS[i], armor ARMORS[i] and accessory ACCESSORIES[i].
local LIST, COUNT, UNIT, STRIDE = 0x369480, 0x36f480, 0x362590, 0x13c
local WEAPON, ARMOR, ACCESSORY = 0x371600, 0x370660, 0x36fd00 -- 100 bytes a row, +0x4a type
local count = 0
local function record(at, kind, no, owner, skill)
  for i = 0, 23 do pcsx2.write8(at + i, 0) end
  pcsx2.write8(at, kind)
  pcsx2.write8(at + 1, no)
  pcsx2.write8(at + 2, owner)
  for i = 0, 3 do pcsx2.write8(at + 0x0e + i, skill and i < 2 and skill + i or 0xff) end
  pcsx2.write16(at + 0x14, 999) -- BP
end
local function bag(kind, no, owner, skill)
  record(LIST + 24 * count, kind, no, owner, skill)
  count = count + 1
end
local function kind_of(data, no) return pcsx2.read8(data + 100 * no + 0x4a) end
L.on_frame(function(n)
  for _, at in ipairs({ 0x2f5d18, 0x2f5d1c, 0x2f5d20 }) do pcsx2.write32(at, 9999999) end
  if n ~= GIVE then return end
  for i, name in ipairs(NAMES) do
    local unit = UNIT + STRIDE * (i - 1)
    for k = 1, 16 do pcsx2.write8(unit + 1 + k, name[k] or 0) end
    for school = 0, 8 do pcsx2.write16(unit + 0x56 + 2 * school, 28) end
    for slot, gear in ipairs({ { WEAPON, WEAPONS }, { ARMOR, ARMORS }, { ACCESSORY, ACCESSORIES } }) do
      local data, no = gear[1], gear[2][i]
      record(unit + 0x6e + 24 * (slot - 1), kind_of(data, no), no, i - 1, slot == 1 and 2 * i - 2)
      bag(kind_of(data, no), no, i - 1, slot == 1 and 2 * i - 2)
    end
  end
  for no = 0, 223 do bag(kind_of(WEAPON, no), no, 0xff, (no + 13) % 27 * 2) end
  for no = 0, 39 do bag(kind_of(ARMOR, no), no, 0xff) end
  for no = 0, 23 do bag(0x40, no, 0xff) end
  for no = 0, 17 do bag(0x80, no, 0xff) end
  pcsx2.write32(COUNT, count)
  L.log("STRESS items " .. count)
end)
