# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon is next; setup (phase 0) is done. Last build: none yet.
- **Done:** Phase 0: repo wired, tools fetched (list in `AGENTS.md`), selfcheck passes on the original disc (boot, input, Lua), `tools/routes/boot.txt` goes from cold boot to the name-entry screen. The standalone PCSX2 boots the disc and takes keyboard input with `tools/emu-config/PCSX2.ini`.
- **Next:** Phase 1. What setup saw on the disc:
  - Raw MODE2/2352 single track, ISO9660, 287,289 sectors. `SYSTEM.CNF` boots `SLPS_201.87` (2,961,532 bytes, LBA 24).
  - Archives: `SCENARIO.DAT` (6.5 MB, LBA 100040), `SOUND.DAT` (103208), `SYSTEM.DAT` (37 MB, 113580), `BATTLE.DAT` (126 MB, 131624), `EVENT.DAT` (151 MB, 193070), `PCM.DAT` (267957). `DUMMY.DAT` (201 MB, 1736) is probably padding: a candidate for growth space, not checked.
  - Engine is RenderWare. The only movie file is `RWSPLASH.PSS` (the RenderWare logo).
  - Title, NEW GAME/LOAD GAME/CONFIG and BEGINNER/NORMAL are already English graphics. The name-entry screen is Japanese (kana grid, かな/カナ/英数 tabs).
  - Archive format, compression, text encoding: not looked at. Compare with `../black-matrix-en/docs/re/` first (same developer).
- **Open bugs:** none
- **Waiting on the user:** nothing
