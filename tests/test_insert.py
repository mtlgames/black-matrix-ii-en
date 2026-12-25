"""Phase 7: the English build writes nowhere but the text, the font, the redrawn artwork and the patched code.

The archives grow, so the check is per unpacked file and archive entry, not the skill's flat romdiff.py."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import build  # noqa: E402
import dat  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402

EXE = "SLPS_201.87"


def dump(bin_path, out):
    subprocess.run([build._tool(build.DUMPSXISO, "dumpsxiso"), "-q", "-x", str(out), "-s", str(out) + ".xml",
                    str(bin_path)], check=True, stdin=subprocess.DEVNULL)
    return out


def leaves(tree, path=()):
    """Every entry of an unpacked archive, empty ones and each container's (shift, count) included."""
    if not isinstance(tree, tuple):
        yield path, tree
        return
    yield path + ("head",), (tree[0], len(tree[1]))
    for i, item in enumerate(tree[1]):
        yield from leaves(item, path + (i,))


def asm_ranges():
    """(file offset, size) of every place asm/text.asm writes: its .area blocks and lone patched instructions."""
    lines = [r.split(";")[0].strip() for r in (ROOT / "asm/text.asm").read_text("utf-8").splitlines()]
    out = []
    for i, line in enumerate(lines):
        if not line.startswith(".org "):
            continue
        at = int(line.split()[1], 16)
        if lines[i + 1].startswith(".area "):
            size = eval(lines[i + 1][6:], {"HERO": insert.HERO_AT})
        else:
            size = 0
            for r in lines[i + 1:]:
                if not r or r.startswith(".") and not r.startswith(".word"):
                    break
                size += 4
        out.append((at - insert.EXE_BASE, size))
    return out


def test_build_writes_only_where_allowed(tmp_path):
    out_bin, _ = build.build(out_dir=tmp_path, name="insert", patch_fn=build.english)
    old, new = dump(build.ORIG_BIN, tmp_path / "old"), dump(out_bin, tmp_path / "new")
    names = sorted(p.name for p in old.iterdir())
    assert names == sorted(p.name for p in new.iterdir())
    changed = [n for n in names if (old / n).read_bytes() != (new / n).read_bytes()]
    assert set(changed) <= {EXE, "SCENARIO.DAT", "SYSTEM.DAT", "BATTLE.DAT", "EVENT.DAT"}, changed

    docs = {p: doc for p, doc in insert.scripts()}
    scripts = {("SCENARIO", int(c.split("/")[1])) for p, d in docs.items() if p.parent.name == "scn"
               for c in d["copies"]}
    tables = {}  # archive entry -> [(off, size)]
    for p, d in docs.items():
        if p.parent.name == "table":
            path = ("SYSTEM", *map(int, d["source"].split("/")[1].split(".")))
            tables[path] = [(s["off"], s["max"]) for s in d["strings"]]
    art = gfx.redrawn(old)
    font = ("SYSTEM", 0)

    for name in ("SCENARIO", "SYSTEM", "BATTLE", "EVENT"):
        tree = dat.unpack((old / f"{name}.DAT").read_bytes())
        want = dict(leaves(gfx.swap(tree, art) if name in gfx.ARCHIVES else tree))
        got = dict(leaves(dat.unpack((new / f"{name}.DAT").read_bytes())))
        assert want.keys() == got.keys(), name
        for path, leaf in want.items():
            key = (name, *path)
            if got[path] == leaf or key in scripts:
                continue
            if key == font:
                assert got[path][:insert.FONT_BYTES] == leaf[:insert.FONT_BYTES], "the original glyphs changed"
            else:
                assert key in tables, f"unexpected change in {key}"
                assert_only(leaf, got[path], tables[key], key)

    rooms = []
    for p, d in docs.items():
        if p.parent.name == "code":
            rooms += [(a - insert.EXE_BASE, n) for a, n in insert.exe_rooms(d["strings"]).items()]
    rooms.append((insert.HERO_AT - insert.EXE_BASE, insert.HERO_ROOM))
    assert_only((old / EXE).read_bytes(), (new / EXE).read_bytes(), rooms + asm_ranges(), EXE)


def assert_only(old, new, ranges, what):
    assert len(old) == len(new), what
    masked = bytearray(new)
    for off, size in ranges:
        masked[off:off + size] = old[off:off + size]
    bad = [i for i, (a, b) in enumerate(zip(old, masked)) if a != b]
    assert not bad, f"{what}: {len(bad)} bytes written outside the allowed ranges, first at {bad[0]:#x}"


def test_polish_list_is_ticked():
    assert not re.findall(r"^\s*- \[ \].*", (ROOT / "docs/polish.md").read_text("utf-8"), re.M)
