"""Phase 5: English encoding, insertion and the width gate."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "tools"))

import entext  # noqa: E402
import groups  # noqa: E402
import insert  # noqa: E402
import lint_text  # noqa: E402
import make_font  # noqa: E402
import pages  # noqa: E402
import psi  # noqa: E402


def units(raw):
    assert len(raw) % 2 == 0
    return [raw[i:i + 2] for i in range(0, len(raw), 2)]


def test_encode_packs_two_letters_a_unit():
    assert entext.encode("Hi!") == b"Hi!\0"
    assert entext.encode("a" + "②" + "b") == b"a\0" + entext.table().encode("②") + b"b\0"
    assert entext.singles("Rei") == b"R\0e\0i\0"


def test_no_english_unit_reads_as_the_end_or_a_pool_reference():
    text = "".join(insert.TORTURE)
    for i in range(len(text)):
        for u in units(entext.encode(text[i:i + 3])):
            assert u != b"\0\0" and u != insert.POOL_REF and u[0] < 0x7f


def test_torture_has_every_printable_character_and_fits():
    assert not {chr(c) for c in range(0x20, 0x7f)} - set("".join(insert.TORTURE))
    budget = groups.budgets()["dialogue"]
    assert all(entext.width(t) <= budget for t in insert.TORTURE)


def test_font_file_matches_the_character_set():
    assert len(make_font.OUT.read_bytes()) == make_font.COUNT * make_font.CELL * 4
    assert all(0 < px <= make_font.CELL for px in entext.advances().values())


def test_unit_name_keeps_the_map_letter_and_the_field_size():
    pool = insert.Pool()
    letter = entext.table().encode("Ａ")
    for en in ("Imp A", "Heavily Armoured Holy Knight A"):
        raw = insert.unit_name("兵士Ａ", en, pool)
        assert raw.endswith(letter) and len(raw) <= insert.NAME_BYTES
    assert insert.unit_name("ジュル", "Julius", pool) == b"Julius"
    assert insert.unit_name("ＭＡ１４６３Ａ", "MA1463A", pool).endswith(letter)  # no space before the letter


def test_code_joined_strings_keep_their_spaces():
    en = {s["id"]: s["en"] for s in insert.json.loads((ROOT / "script/code/slps.json").read_text("utf-8"))["strings"]}
    assert en["slps:002bfba8"].endswith(" ") and en["slps:002b5a20"].endswith(" ")  # a digit follows
    assert en["slps:002bfbc8"].startswith(" ") and en["slps:002bfbc8"].endswith(" ")


def test_skill_need_is_always_14_bytes():
    pool = insert.Pool()
    for en in ("Lv ", "Req. Skill Lv ", "Required Skill Level "):
        raw = insert.skill_need(en, pool)
        assert len(raw) == 14 and b"\0\0" not in units(raw)[:3] + units(raw)[4:]


def test_pool_shares_copies_and_put_checks_the_room():
    pool = insert.Pool()
    a, b = pool.ref(b"abcd"), pool.ref(b"abcd")
    assert a == b and a[:2] == insert.POOL_REF
    at = struct.unpack("<H", a[2:])[0] * 2
    assert pool.data[at:at + 6] == b"abcd\0\0" and at > 0
    blob = bytearray(b"\xff" * 12)
    insert.put(blob, 2, 8, b"0123456789", pool)
    assert blob[:4] == b"\xff\xff" + insert.POOL_REF and blob[6:10] == bytes(4) and blob[10:] == b"\xff\xff"


def test_every_group_has_a_box():
    boxes = groups.budgets()
    assert {g for _, g, _, _ in lint_text.records()} == set(boxes)


def test_width_gate_catches_a_long_line_and_different_no():
    rows = [("a", "yes_no", "", "No"), (lint_text.NO[0], "yes_no", "", "No"), (lint_text.NO[1], "yes_no", "", "Nah"),
            ("b", "dialogue", "", "W" * 40)]
    found = list(lint_text.problems(rows, {"yes_no": 290, "dialogue": 369}))
    assert len(found) == 2 and found[0].startswith("b [dialogue]") and "same word" in found[1]


def test_windows_file_is_current():
    ids = groups.windows()
    assert set(ids.values()) == {"dialogue_battle", "narration_side"}
    known = {i.split("+")[0] for i, g, _, _ in lint_text.records() if g in ("dialogue_battle", "narration_side")}
    assert known == set(ids)


def test_page_layout_and_rebuild():
    long = "This sentence fills about one line of the box. " * 4
    shown = pages.layout(long.strip(), 369, 3, True)
    assert len(shown) == 2 and all(len(p) <= 3 for p in shown) and shown[0][-1].endswith("box.")
    assert " ".join(sum(shown, [])) == long.strip()
    assert all(entext.width(line) <= 369 for p in shown for line in p)
    assert len(pages.layout(long.strip(), 369, 2, False)) == 1  # not free: stays one page, for the gate to report
    assert pages.layout(r"One\nTwo", 369, 3, True) == [["One", "Two"]]
    blob = b"PSI3" + struct.pack("<3I", 0x20, 0, 0) + struct.pack("<2H", 9, 0x17) + b"\x82\xa0\0\0" \
        + struct.pack("<4H", 9, 0x17, 0, 0x0d)
    page = pages.Page(["s:10", "s:18"], "dialogue", "", 3, True)
    toks = psi.tokenize(psi.rebuild(blob, pages.tokens(page, long.strip(), 369)))[0]
    assert [t.key for t in toks] == ["09/17"] * 3 + ["09/18"] + ["09/17"] * len(shown[1]) + ["0d"]
