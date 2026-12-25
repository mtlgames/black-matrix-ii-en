"""Phase 6 artwork: layouts round-trip, and every surveyed image with Japanese is redrawn or marked kept."""
import fnmatch
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import anp  # noqa: E402
import dat  # noqa: E402
import gfx  # noqa: E402

FILES = ROOT / "work/iso/files"


def leaves():
    return {f"{name}/{'.'.join(map(str, path))}": leaf for name in gfx.ARCHIVES
            for path, leaf in dat.walk((FILES / f"{name}.DAT").read_bytes())}


def test_layouts_round_trip():
    layouts = [leaf for leaf in leaves().values() if leaf[:4] == b"ANP "]
    assert len(layouts) > 100
    assert all(anp.Anp(leaf).build() == leaf for leaf in layouts)


def test_survey_is_redrawn_or_kept():
    survey = (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\w+)/(\S[^|]*?) \|[^|]*\| (redrawn|kept: [^|]+) \|$", survey, re.M)
    table = survey.split("| Id | Content | State |")[1].split("\n## ")[0]
    assert len(rows) == table.count("\n| ")
    images = {k: leaf for k, leaf in leaves().items() if leaf[:4] == b"RWI "}
    new = gfx.redrawn(FILES)
    missing = []
    for archive, ids, state in rows:
        for one in ids.split(", "):
            hits = [k for k in images if fnmatch.fnmatch(k, f"{archive}/{one}") and k.count(".") == one.count(".")]
            assert hits, one
            if state == "redrawn":
                missing += [k for k in hits if new.get(hashlib.sha1(images[k]).digest(), (0, images[k]))[1] == images[k]]
    # caught by the *.3 row without Japanese: "Thinking" cursor, titles "Black/Matrix II" and "MATRIX", a face
    assert sorted(missing) == ["BATTLE/105.3", "BATTLE/188.3", "BATTLE/51.3", "BATTLE/6.3"]
