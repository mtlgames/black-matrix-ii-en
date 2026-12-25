"""Phase 3 identity build tests: disc unpack/repack and recursive .DAT unpack/repack."""
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build  # noqa: E402
import dat  # noqa: E402


def expected_sha1():
    for line in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            return line.split(None, 1)[0].lower()
    raise AssertionError("no hash in rom.sha1")


def test_dat_pack_alignment_and_empties():
    blob = dat.pack([b"abc", None, b"", b"0123456789abcdef"], shift=4)
    entries = dat.parse(blob)
    assert entries is not None
    assert len(entries) == 4
    # header 8 + 4*8 = 40 -> padded to 48 (unit 16); entry 0 padded to 16; entries 1-2 empty; entry 3 is 16 bytes
    assert entries == [(48, 16), (64, 0), (64, 0), (64, 16)]
    assert blob[48:64] == b"abc" + b"\0" * 13
    assert blob[64:80] == b"0123456789abcdef"
    assert dat.repack(blob) == blob


def test_identity_build_matches_original(tmp_path):
    out_bin, out_cue = build.build(out_dir=tmp_path, name="identity", repack_dats=True)
    assert out_bin.is_file()
    assert out_cue.is_file()
    with open(out_bin, "rb") as f:
        got = hashlib.file_digest(f, "sha1").hexdigest()
    assert got == expected_sha1()
    cue_text = out_cue.read_text(encoding="utf-8")
    assert 'FILE "identity.bin" BINARY' in cue_text
