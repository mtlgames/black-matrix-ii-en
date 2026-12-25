# Disc, archives, free space

- **verified** MODE2/2352, one track. `tools/disc.py` reads it; `tools/mkpsxiso/.../dumpsxiso -x work/iso/files -s work/iso/layout.xml BIN` unpacks (most recon scripts read `work/iso/files`).
- **verified** (`tests/test_recon.py`) `.DAT` archive: `u16 count, u16 1, u32 shift, count x (u32 off, u32 size)` in `1 << shift` units. Top level shift 11 (sectors), nested containers 4 (and others). Entries chain back to back. `tools/dat.py`.
- Contents: SCENARIO 351 `PSI3` scripts; SYSTEM font/UI images/item tables; BATTLE and EVENT mostly `RWI ` images and RenderWare data; SOUND, PCM audio.
- **guess** files are found by name (`\SYSTEM.DAT;1` etc. in the EXE), so they can grow and move. The values of SOUND's and BATTLE's LBA each occur once as a word in the EXE (0x213130, 0x153c82): likely coincidence. Phase 3/5 must grow a file and boot.
- Free space: `DUMMY.DAT` is 201 MB of zeros (LBA 1736); shrink it if the image must not grow. EXE: zero runs of 16 KB (file 0x1aca28) and 6.5 KB (0x1a9450) are **candidates only**, not tested. ELF: one PT_LOAD at 0x100000 (file 0x80, filesz 0x1c5f80, memsz 0x28a100).
