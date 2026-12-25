"""The debug tool's scene table agrees with the game's own script names, and every scene is listed."""
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / 'tools'))
sys.path.append(str(ROOT / 'tools' / 'debug'))

import dat  # noqa: E402
import disc  # noqa: E402
import force  # noqa: E402
import numpy as np  # noqa: E402
import psi  # noqa: E402
import rwtex  # noqa: E402
import save  # noqa: E402
import strings  # noqa: E402

WARP = (ROOT / 'tools/debug/warp.lua').read_text('utf-8')
LISTED = [line.split('\t')[0] for line in (ROOT / 'tools/debug/scenes.tsv').read_text('utf-8').splitlines()
          if not line.startswith('#')]


def test_unswizzle_moves_every_pixel_once():
    for w, h in ((32, 32), (128, 64), (256, 256)):
        block = np.arange(w * h)
        assert (np.sort(rwtex.unswizzle8(block, w, h), axis=None) == block).all()


def test_forced_script_is_a_whole_psi3_script():
    code = force.script('0a/46;09/04 1')
    assert code[:4] == b'PSI3' and len(code) % 4 == 0
    assert [t.key for t in psi.tokenize(code)[0]][:3] == ['0a/46', '09/04', '10']


def test_scene_ids_match_the_script_table():
    names = strings.script_names()
    added = re.findall(r'^add\("(\w+)", (\d+),', WARP, re.M)
    assert added
    entries = dat.parse(disc.read('SCENARIO.DAT'))
    for name, number in added:
        if not name.startswith('camp'):
            assert names[int(number)] == name
        assert entries[int(number)][1], name
    assert {name for name, _ in added} <= set(LISTED)


def test_save_sums_and_ecc():
    data = bytes(range(8)) * 8  # 64 bytes: word sums cover the first 8 words (half), byte counts all 64
    first = 4 * (0x03020100 + 0x07060504)
    assert struct.unpack('<8Q', save.checksum(data)) == (first, 0, 0, 8, 8, first + 16, first + 16, 0)
    # the card's code for an erased (all 00) and a one-bit-set chunk
    assert save.ecc(bytes(128)) == bytes((0x77, 0x7f, 0x7f))
    assert save.ecc(b'\x01' + bytes(127)) == bytes((0x70, 0x00, 0x7f))


def test_viewer_strings():
    # A01AX holds the default name; AS20X holds dialogue
    assert any(text == 'レイジ' for _, text in strings.strings(28))
    assert len(list(strings.strings(9))) >= 30
