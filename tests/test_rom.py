"""rom.sha1 names the one dump this repo patches."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_rom_listing_names_one_dump():
    rows = [r for r in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines() if r and not r.startswith("#")]
    assert [r.split(None, 1) for r in rows] == [
        ["51355e0e5309ed7ced934e570893400dbd42ee08", "rom/Black-Matrix II (Japan).bin"]]
