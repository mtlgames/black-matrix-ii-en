"""Phase 4 extraction tests: table roundtrip, PSI3 identity rebuild, string roundtrip, and coverage."""
import json
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / 'tools'))

import check_rom  # noqa: E402
import dat  # noqa: E402
import disc  # noqa: E402
import extract  # noqa: E402
import psi  # noqa: E402
import tbl  # noqa: E402


@pytest.fixture(scope='module')
def table():
    return tbl.Table.load(ROOT / 'tbl/jp.tbl')


@pytest.fixture(scope='module')
def extracted():
    return extract.extract_all()


def test_dump():
    check_rom.check()


def test_table_bijective(table):
    assert len(table.dec) == len(table.enc)
    assert len(table.ctrl) == len(table.ctrl_enc)
    for code, val in table.dec.items():
        assert table.encode(val) == code, (code.hex(), val)
    for code, (name, argc) in table.ctrl.items():
        assert argc == 0
        assert table.encode(f'{{{name}}}') == code, (code.hex(), name)


def test_psi3_identity_all_scripts():
    """Every one of the 351 SCENARIO.DAT scripts tokenizes cleanly and rebuilds byte-identically."""
    scen = disc.read('SCENARIO.DAT')
    count = 0
    for path, leaf in dat.walk(scen):
        toks, end = psi.tokenize(leaf)
        assert end <= len(leaf), path
        assert not any(leaf[end:]), f'nonzero tail in SCENARIO/{path[0]}'
        rebuilt = psi.rebuild(leaf)
        assert rebuilt == leaf, f'identity mismatch in SCENARIO/{path[0]}'
        count += 1
    assert count == 351


def test_string_roundtrip_all_scripts(table):
    """encode(decode(raw)) == raw for every string in all 351 SCENARIO.DAT scripts, plus psi.rebuild roundtrip."""
    scen = disc.read('SCENARIO.DAT')
    total = 0
    for path, leaf in dat.walk(scen):
        toks, _ = psi.tokenize(leaf)
        reenc = {}
        for t in toks:
            if t.key not in psi.TEXT_OPS:
                continue
            raw = t.strings[0]
            text = extract.decode_bytes(table, raw)
            assert extract.encode_bytes(table, text) == raw, (path[0], hex(t.off), text)
            assert '[' not in text, f'unknown byte escape in SCENARIO/{path[0]}:{t.off:#x}: {text}'
            reenc[t.off] = extract.encode_bytes(table, text)
            total += 1
        assert psi.rebuild(leaf, reenc) == leaf
    assert total > 46000


def test_string_roundtrip_tables(table, extracted):
    """Every SYSTEM/4.0.* table string roundtrips byte-identically and non-text columns hold no kana."""
    sys_leaves = {'SYSTEM/' + '.'.join(map(str, p)): l for p, l in dat.walk(disc.read('SYSTEM.DAT'))}
    total = 0
    for name, (leaf_path, head, stride, fields) in extract.TABLES.items():
        leaf = sys_leaves[leaf_path]
        doc = extracted[f'table/{name}.json']
        assert (len(leaf) - head) % stride == 0
        covered = set()
        buf = bytearray(leaf)
        for s in doc['strings']:
            enc = extract.encode_bytes(table, s['jp'])
            assert len(enc) <= s['max'], s['id']
            assert '[' not in s['jp'], f'unknown escape in {s["id"]}: {s["jp"]}'
            # Verify raw bytes at offset match re-encoded bytes + NUL padding
            raw = leaf[s['off']:s['off'] + s['max']]
            for i in range(0, s['max'], 2):
                if raw[i:i + 2] == b'\x00\x00':
                    assert not any(raw[i + 2:]), f'nonzero after NUL in {s["id"]}'
                    raw = raw[:i]
                    break
            assert enc == raw, s['id']
            buf[s['off']:s['off'] + s['max']] = enc + b'\x00' * (s['max'] - len(enc))
            total += 1
        assert bytes(buf) == leaf, f'table roundtrip mismatch: {name}'

        # Coverage: no kana-like Shift-JIS pair outside extracted field spans
        rows = (len(leaf) - head) // stride
        for r in range(rows):
            base = head + r * stride
            for _, off, ln in fields:
                covered.update(range(base + off, base + off + ln))
        for off in range(head, len(leaf) - 3, 2):
            if off in covered:
                continue
            w0 = (leaf[off] << 8) | leaf[off + 1]
            w1 = (leaf[off + 2] << 8) | leaf[off + 3]
            # 2+ consecutive hiragana/katakana chars outside text fields would indicate a missed column
            assert not (0x829F <= w0 <= 0x8396 and 0x829F <= w1 <= 0x8396), (name, hex(off), hex(w0), hex(w1))
    assert total == 823


def test_string_roundtrip_and_coverage_exe(table, extracted):
    """Every SLPS_201.87 extracted string roundtrips byte-identically and covers all kana runs in 0x2b5000..0x2c5f80."""
    exe = disc.read('SLPS_201.87')
    doc = extracted['code/slps.json']
    covered = set()
    buf = bytearray(exe)
    for s in doc['strings']:
        addr = int(s['addr'], 16)
        off = int(s['off'], 16)
        assert off == addr - extract.EXE_BASE
        raw = exe[off:off + s['len']]
        enc = extract.encode_bytes(table, s['jp'])
        assert enc == raw, s['id']
        assert '[' not in s['jp'], f'unknown escape in {s["id"]}: {s["jp"]}'
        assert exe[off + s['len']:off + s['len'] + 2] == b'\x00\x00', s['id']
        buf[off:off + s['len']] = enc
        covered.update(range(addr, addr + s['len']))
    assert bytes(buf) == exe

    # Ensure the 5 indirectly referenced strings are present
    got_addrs = {int(s['addr'], 16) for s in doc['strings']}
    assert extract.EXE_KEEP_UNREF <= got_addrs

    # Coverage: scan ALL of 0x2b5000..0x2c5f80 (both byte phases) for runs of >= 2 kana chars
    gaps = []
    for phase in (0, 1):
        p = 0x2b5000 + phase
        while p < 0x2c5f80 - 3:
            w0 = (exe[p - extract.EXE_BASE] << 8) | exe[p - extract.EXE_BASE + 1]
            w1 = (exe[p - extract.EXE_BASE + 2] << 8) | exe[p - extract.EXE_BASE + 3]
            if 0x829F <= w0 <= 0x8396 and 0x829F <= w1 <= 0x8396:
                # Filter out ASCII/float/pointer bytes that happen to land in 0x82xx-0x83xx
                try:
                    c0 = bytes((w0 >> 8, w0 & 0xFF)).decode('cp932')
                    c1 = bytes((w1 >> 8, w1 & 0xFF)).decode('cp932')
                except UnicodeDecodeError:
                    p += 2
                    continue
                if ('\u3040' <= c0 <= '\u30ff' and '\u3040' <= c1 <= '\u30ff'
                        and p not in covered and (p + 2) not in covered):
                    gaps.append((hex(p), phase, c0 + c1))
            p += 2
    assert not gaps, f'uncovered kana runs in SLPS_201.87: {gaps[:10]}'


def test_script_dir_matches_extracted(extracted):
    """script/ on disk matches extract_all() in file set, ids, and jp fields."""
    on_disk = {
        p.relative_to(ROOT / 'script').as_posix()
        for p in (ROOT / 'script').rglob('*.json')
    }
    assert on_disk == set(extracted.keys())
    for rel, doc in extracted.items():
        disk_doc = json.loads((ROOT / 'script' / rel).read_text(encoding='utf-8'))
        assert disk_doc['source'] == doc['source'], rel
        assert disk_doc['copies'] == doc['copies'], rel
        assert [(s['id'], s['jp']) for s in disk_doc['strings']] == [(s['id'], s['jp']) for s in doc['strings']], rel
