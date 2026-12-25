"""Phase 6 artwork: layouts round-trip, and every surveyed image with Japanese is redrawn or marked kept."""
import fnmatch
import hashlib
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import anp  # noqa: E402
import dat  # noqa: E402
import disc  # noqa: E402
import gfx  # noqa: E402
import gfx_atlas  # noqa: E402
import numpy as np  # noqa: E402
import pytest  # noqa: E402
import rectcover  # noqa: E402
import rwi  # noqa: E402

@pytest.fixture(scope="module")
def files(tmp_path_factory):  # from the disc: work/ is not in git and clean.py empties it
    out = tmp_path_factory.mktemp("files")
    for name in gfx.ARCHIVES:
        (out / f"{name}.DAT").write_bytes(disc.read(f"{name}.DAT"))
    return out


def leaves(files):
    return {f"{name}/{'.'.join(map(str, path))}": leaf for name in gfx.ARCHIVES
            for path, leaf in dat.walk((files / f"{name}.DAT").read_bytes())}


def test_layouts_round_trip(files):
    layouts = [leaf for leaf in leaves(files).values() if leaf[:4] == b"ANP "]
    assert len(layouts) > 100
    assert all(anp.Anp(leaf).build() == leaf for leaf in layouts)


# rectcover takes a close neighbour for the background and then counts the empty columns before it as text
NEIGHBOUR = {
    ("SYSTEM/15.2", (0, 24, 56, 24)),    # x 52-55 empty, "No" from 56
    ("SYSTEM/20.0", (0, 288, 224, 64)),  # x 221-224 empty, the cursor's glow from 225
    ("SYSTEM/21.0", (0, 64, 80, 32)),    # x 66-80 empty, "Mono" from 81
    ("SYSTEM/21.0", (0, 96, 80, 32)),    # the same, grey
    ("SYSTEM/21.0", (0, 192, 96, 32)),   # inside the old "Vibration", cleared by the next label's box
}


def test_label_boxes_cover_the_japanese(files):
    images, short = leaves(files), []
    for key, labels in gfx_atlas.label_rows().items():
        px = [list(map(tuple, row)) for row in np.asarray(rwi.decode(images[key]))[..., :3].tolist()]
        for box, *_ in labels:
            *past, art = rectcover.spill(px, box)
            if any(past) and not art and (key, box) not in NEIGHBOUR:
                short.append((key, box, past))
    assert not short


def test_blank_digit_of_the_save_screen_stays_blank(files):
    # the game draws cut 0 for a number's leading places; "or more" once ran into it
    (_, new), = gfx.redrawn(files, "SYSTEM/1.0").values()
    x, y, w, h = struct.unpack_from("<4H", new, int.from_bytes(new[0x2c:0x30], "little"))
    assert not np.asarray(rwi.decode(new).convert("RGBA"))[y:y + h, x:x + w, 3].any()


def test_speaker_plates_let_the_portrait_through(files):
    images = leaves(files)
    old = [images[f"SYSTEM/24.5.{n}"] for n in range(11, 15)]
    new = gfx.redrawn(files, "SYSTEM/24.5.")
    tiles = np.concatenate([np.asarray(rwi.decode(new[hashlib.sha1(leaf).digest()][1]))[:256, :192, 3].reshape(8, 32, 192)
                            for leaf in old])[:31]
    bar = np.concatenate([np.asarray(rwi.decode(leaf))[:256, :192, 3].reshape(8, 32, 192) for leaf in old])[:31].min(0)
    assert (tiles[:, bar > 0] == 255).all()
    assert ((tiles == 0).sum((1, 2)) > 600).all()  # around the torn bar and the letters


def test_survey_is_redrawn_or_kept(files):
    survey = (ROOT / "docs/re/graphics.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\w+)/(\S[^|]*?) \|[^|]*\| (redrawn|kept: [^|]+) \|$", survey, re.M)
    table = survey.split("| Id | Content | State |")[1].split("\n## ")[0]
    assert len(rows) == table.count("\n| ")
    images = {k: leaf for k, leaf in leaves(files).items() if leaf[:4] == b"RWI "}
    new = gfx.redrawn(files)
    missing = []
    for archive, ids, state in rows:
        for one in ids.split(", "):
            hits = [k for k in images if fnmatch.fnmatch(k, f"{archive}/{one}") and k.count(".") == one.count(".")]
            assert hits, one
            if state == "redrawn":
                missing += [k for k in hits if new.get(hashlib.sha1(images[k]).digest(), (0, images[k]))[1] == images[k]]
    # caught by the *.3 row without Japanese: "Thinking" cursor, titles "Black/Matrix II" and "MATRIX", a face
    assert sorted(missing) == ["BATTLE/105.3", "BATTLE/188.3", "BATTLE/51.3", "BATTLE/6.3"]
