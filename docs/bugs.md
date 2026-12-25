# Playtest reports

Agent playtest of 2026-12-26 (chapters 1-5, battle, camp; build SHA-1 `0e113637...`, sessions in `work/playtest/`).
Every line is fixed or ruled. The fixes are artwork only (release build SHA-1 `271c2508...`): re-checked by the screen
tour and visual QA, not replayed by the playtesters.

- [x] Save/Load header: stray dashes above the numbers - fixed: "or more" ran into the blank digit cell
  (`tests/test_gfx.py`).
- [x] Total Battle Report: grey ghost boxes above the labels - fixed: the erase fill is capped (`tools/gfx_atlas.py`).
- [x] Formation plaque: word tiny - fixed: taller, narrower letters.
- [x] Chapter 3 battle card stays over the map after sortie - ruled: the Japanese disc does the same from the same
  warp.
- [x] "Need Free Space 66KByte or more": awkward - ruled: follows the original's pieces (必要 / 空き容量 / 66KByte / 以上).
- [x] Config "Limits some of the camera work during battle." unclear about ON - ruled: as ambiguous as the Japanese.
- [x] Retry popup reads like an equation ("[ENEMY RANK] = strength of the enemy") - ruled: the Japanese is the same
  equation.
- [x] "He may be newly revived, he may be weak..." / "...you do not even measure up." - ruled: reads well enough.
- [x] START menu "Turn" shows the turn banner and does not end the turn - ruled: the game's behaviour, no code changed
  there (not compared on the Japanese disc).
- [x] Skill help without a full stop ("Strikes in 4 directions") - ruled: labels carry none.
- [x] Hero shown as "ReijiA" - ruled: the debug warp mashes through name entry and adds a letter.
