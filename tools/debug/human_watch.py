"""Human QA on PS2: file each Page Down in the PCSX2 window as work/qa/human/NNN/ (shot.png, state.p2s).

The skill's humanqa.py has no PS2 backend. Page Down is bound in tools/emu-config/PCSX2.ini to a
screenshot plus a savestate. Prints one REPORT line per press; run it while the user plays.
"""
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EMU = ROOT / "tools" / "pcsx2"
OUT = ROOT / "work" / "qa" / "human"


def scan():
    files = [*(EMU / "snaps").rglob("*.png"), *(EMU / "sstates").glob("*.p2s")]
    return {p: (p.stat().st_mtime_ns, p.stat().st_size) for p in files}


def next_dir():
    OUT.mkdir(parents=True, exist_ok=True)
    used = [int(d.name) for d in OUT.iterdir() if d.name.isdigit()]
    d = OUT / f"{max(used, default=0) + 1:03d}"
    d.mkdir()
    return d


def main():
    seen = scan()
    print("WATCHING", flush=True)
    while True:
        time.sleep(1)
        if all(seen.get(p) == s for p, s in scan().items()):
            continue
        time.sleep(3)  # the shot and the state of one press land within this
        now = scan()
        while (later := scan()) != now:  # still being written
            now = later
            time.sleep(1)
        new = [p for p, s in now.items() if seen.get(p) != s]
        seen = now
        d = next_dir()
        for suffix, name in ((".png", "shot"), (".p2s", "state")):
            found = sorted((p for p in new if p.suffix == suffix), key=lambda p: now[p])
            for i, p in enumerate(found):
                shutil.copy2(p, d / f"{name}{i + 1 if i else ''}{suffix}")
        print("REPORT", d.name, *sorted(p.name for p in d.iterdir()), flush=True)


if __name__ == "__main__":
    sys.exit(main())
