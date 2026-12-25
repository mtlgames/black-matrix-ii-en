"""Extract all Black/Matrix II text (SCENARIO.DAT PSI3 scripts, SYSTEM/4.0.* tables, SLPS_201.87 strings) -> script/.

Output layout (JSON, indent=1, ensure_ascii=False, LF newlines):
  script/scn/NNNN.json   unique PSI3 scripts containing text (`copies` lists all SCENARIO.DAT indices with same bytes)
  script/table/*.json    SYSTEM.DAT 4.0.0-4.0.4 item/weapon/armor/accessory/skill tables
  script/code/slps.json  SLPS_201.87 UI, menu, help, save/load, default name, and name-entry grid strings

Usage:
  python -X utf8 tools/extract.py          # writes only missing files (never clobbers English)
  python -X utf8 tools/extract.py --force  # overwrites script/
"""
import bisect
import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / 'tools'))

import dat  # noqa: E402
import disc  # noqa: E402
import elfsym  # noqa: E402
import psi  # noqa: E402
import tbl  # noqa: E402

OUT = ROOT / 'script'
TBL_PATH = ROOT / 'tbl/jp.tbl'
EXE_BASE = 0xfff80

# SYSTEM.DAT table layouts: name -> (leaf_path, header_size, row_stride, [(field, off_in_row, max_bytes), ...])
TABLES = {
    'weapon': ('SYSTEM/4.0.0', 0x10, 0x64, [('name', 0x00, 20), ('desc1', 0x14, 24), ('desc2', 0x2c, 24)]),
    'armor': ('SYSTEM/4.0.1', 0x10, 0x64, [('name', 0x00, 20), ('desc1', 0x14, 24), ('desc2', 0x2c, 24)]),
    'accessory': ('SYSTEM/4.0.2', 0x10, 0x64, [('name', 0x00, 20), ('desc1', 0x14, 24), ('desc2', 0x2c, 24)]),
    'item': ('SYSTEM/4.0.3', 0x10, 0x78, [('name', 0x00, 20), ('desc1', 0x14, 24), ('desc2', 0x2c, 24), ('desc3', 0x44, 24)]),
    'skill': ('SYSTEM/4.0.4', 0x10, 0x78, [('name', 0x00, 20), ('desc1', 0x14, 24), ('desc2', 0x2c, 24), ('desc3', 0x44, 24), ('desc4', 0x5c, 20)]),
}

# SLPS_201.87 text scan range (after FontCode/Sjis2Code)
EXE_SCAN_LO = 0x2b5a00
EXE_SCAN_HI = 0x2c3000

# Strings in SLPS_201.87 that have no direct 32-bit data pointer or lui+addiu in the quick scan
# (indirectly indexed from adjacent clear-data/slot arrays, verified real strings).
EXE_KEEP_UNREF = {0x2bd9e0, 0x2bda00, 0x2bda20, 0x2bdac0, 0x2bdad0}


def load_table():
    return tbl.Table.load(TBL_PATH)


def decode_bytes(table, raw):
    """Decode an exact even-length Shift-JIS byte sequence via tbl.Table."""
    if not raw:
        return ''
    text, used = table.decode(raw, 0, length=len(raw))
    assert used == len(raw), (used, len(raw))
    return text


def encode_bytes(table, text):
    """Inverse of decode_bytes."""
    return table.encode(text)


def load_scelst(exe):
    """Map SCENARIO.DAT entry index -> game script name from the SceLst pointer table."""
    syms = {n: (a, z) for a, z, t, n in elfsym.symbols(exe)}
    if 'SceLst' not in syms:
        return {}
    addr, size = syms['SceLst']
    out = {}
    for i in range(size // 4):
        ptr = struct.unpack_from('<I', exe, addr - EXE_BASE + 4 * i)[0]
        if not ptr:
            continue
        p = ptr - EXE_BASE
        name = exe[p:exe.index(b'\0', p)].decode('ascii', 'replace')
        if name and name != 'NULL':
            out[i] = name
    return out


def script_strings(idx, blob, table):
    toks, _ = psi.tokenize(blob)
    out = []
    for t in toks:
        if t.key not in psi.TEXT_OPS:
            continue
        raw = t.strings[0]
        if not raw:
            continue
        out.append({
            'id': f's{idx:04d}:{t.off:05x}',
            'op': t.key,
            'kind': psi.TEXT_OPS[t.key],
            'jp': decode_bytes(table, raw),
            'en': '',
        })
    return out


def table_strings(name, blob, table):
    _, head, stride, fields = TABLES[name]
    body = len(blob) - head
    assert body % stride == 0, (name, body, stride)
    rows = body // stride
    out = []
    for r in range(rows):
        row = blob[head + r * stride:head + (r + 1) * stride]
        for fname, off, max_bytes in fields:
            raw = row[off:off + max_bytes]
            # First 2-byte aligned 00 00 terminates the string.
            for i in range(0, max_bytes, 2):
                if raw[i:i + 2] == b'\x00\x00':
                    raw = raw[:i]
                    break
            if not raw:
                continue
            out.append({
                'id': f'{name}:{r}.{fname}',
                'row': r,
                'field': fname,
                'off': head + r * stride + off,
                'max': max_bytes,
                'jp': decode_bytes(table, raw),
                'en': '',
            })
    return out


def _exe_kind(addr, sym, text):
    if sym.startswith(('NameHiragana', 'NameKatakana', 'NameAlphameric')):
        return 'grid'
    stripped = text.strip('\u3000')
    if stripped and all(ch in '０１２３４５６７８９ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ－：' for ch in stripped):
        return 'digit'
    if len(stripped) == 1 and stripped in 'ＡＢＣＤＥＦＧＨＷ':
        return 'symbol'
    if addr in (0x2c0110, 0x2c0130, 0x2c0150, 0x2c0170):
        return 'label'
    return 'text'


def _exe_refs(exe):
    """Collect addresses in [EXE_SCAN_LO, EXE_SCAN_HI) targeted by data pointers or lui+addiu."""
    refs = set(EXE_KEEP_UNREF)
    for a in range(0x2b5000, 0x2c5f80, 4):
        v = struct.unpack_from('<I', exe, a - EXE_BASE)[0]
        if EXE_SCAN_LO <= v < EXE_SCAN_HI:
            refs.add(v)
    regs = {}
    for a in range(0x100000, 0x290000, 4):
        w = struct.unpack_from('<I', exe, a - EXE_BASE)[0]
        op = w >> 26
        rs = (w >> 21) & 0x1f
        rt = (w >> 16) & 0x1f
        imm = w & 0xffff
        if op == 0x0f:
            regs[rt] = imm << 16
        elif op == 0x09 and rs in regs:
            simm = imm - 0x10000 if imm >= 0x8000 else imm
            tgt = regs[rs] + simm
            if EXE_SCAN_LO <= tgt < EXE_SCAN_HI:
                refs.add(tgt)
    return refs


def exe_strings(exe, table):
    syms = elfsym.symbols(exe)
    named = sorted({a: n for a, z, t, n in syms if a >= 0x100000 and not n.startswith('.')}.items())
    addrs = [a for a, _ in named]

    def symname(a):
        i = bisect.bisect_right(addrs, a) - 1
        if i < 0 or a - addrs[i] > 0x200:
            return ''
        return named[i][1] + (f'+{a - addrs[i]:#x}' if a != addrs[i] else '')

    # Valid 16-bit codes from table (all 2-byte keys)
    valid = {int.from_bytes(k, 'big') for k in table.dec} | {int.from_bytes(k, 'big') for k in table.ctrl}
    refs = _exe_refs(exe)

    # Extract fixed 9x10 name-entry grids first (exact symbol bounds).
    grid_ranges = []
    sym_map = {n: (a, z) for a, z, t, n in syms}
    out = []
    for gname in ('NameHiragana', 'NameKatakana', 'NameAlphameric'):
        base, size = sym_map[gname]
        grid_ranges.append((base, base + size))
        for r in range(size // 22):
            a = base + r * 22
            raw = exe[a - EXE_BASE:a - EXE_BASE + 20]
            assert exe[a - EXE_BASE + 20:a - EXE_BASE + 22] == b'\x00\x00'
            out.append({
                'id': f'slps:{a:08x}',
                'addr': f'{a:08x}',
                'off': f'{a - EXE_BASE:06x}',
                'len': len(raw),
                'max': 20,
                'sym': f'{gname}+{r * 22:#x}' if r else gname,
                'kind': 'grid',
                'jp': decode_bytes(table, raw),
                'en': '',
            })

    def in_grid(addr):
        return any(lo <= addr < hi for lo, hi in grid_ranges)

    p = EXE_SCAN_LO
    while p < EXE_SCAN_HI:
        if in_grid(p):
            p += 2
            continue
        q = p
        while q < EXE_SCAN_HI and not in_grid(q):
            c = (exe[q - EXE_BASE] << 8) | exe[q - EXE_BASE + 1]
            if c == 0:
                break
            if c not in valid:
                q = -1
                break
            q += 2
        if q > p:
            raw = exe[p - EXE_BASE:q - EXE_BASE]
            has_ref = p in refs
            if has_ref or len(raw) >= 4:
                txt = decode_bytes(table, raw)
                has_nonspace = any(ch != '\u3000' for ch in txt)
                has_jp = any(
                    ('぀' <= ch <= 'ヿ') or ('一' <= ch <= '龥') or ('！' <= ch <= '～') or ('①' <= ch <= '⑧')
                    for ch in txt
                )
                if has_nonspace and (has_ref or has_jp) and not (len(raw) == 2 and not has_ref):
                    sn = symname(p)
                    out.append({
                        'id': f'slps:{p:08x}',
                        'addr': f'{p:08x}',
                        'off': f'{p - EXE_BASE:06x}',
                        'len': len(raw),
                        'max': len(raw),  # conservative; phase 5 measures or relocates
                        'sym': sn,
                        'kind': _exe_kind(p, sn, txt),
                        'jp': txt,
                        'en': '',
                    })
            p = q + 2
            continue
        p += 2

    out.sort(key=lambda s: int(s['addr'], 16))
    return out


def extract_all():
    """Return {relative_json_path: document} directly from the original disc."""
    table = load_table()
    exe = disc.read('SLPS_201.87')
    scelst = load_scelst(exe)

    docs = {}

    # 1. SCENARIO.DAT (dedupe byte-identical leaves via `copies`)
    scen_blob = disc.read('SCENARIO.DAT')
    by_hash = {}
    leaf_data = {}
    for path, leaf in dat.walk(scen_blob):
        idx = path[0]
        h = hashlib.sha1(leaf).digest()
        by_hash.setdefault(h, []).append(idx)
        leaf_data[idx] = leaf

    seen_hash = set()
    for path, leaf in dat.walk(scen_blob):
        idx = path[0]
        h = hashlib.sha1(leaf).digest()
        if h in seen_hash:
            continue
        seen_hash.add(h)
        strings = script_strings(idx, leaf, table)
        if not strings:
            continue
        copies = by_hash[h]
        doc = {
            'source': f'SCENARIO/{idx}',
            'copies': [f'SCENARIO/{c}' for c in copies],
        }
        if idx in scelst:
            doc['name'] = scelst[idx]
        doc['strings'] = strings
        docs[f'scn/{idx:04d}.json'] = doc

    # 2. SYSTEM.DAT 4.0.0-4.0.4 tables
    sys_leaves = {'SYSTEM/' + '.'.join(map(str, p)): l for p, l in dat.walk(disc.read('SYSTEM.DAT'))}
    for name, (leaf_path, head, stride, fields) in TABLES.items():
        leaf = sys_leaves[leaf_path]
        docs[f'table/{name}.json'] = {
            'source': leaf_path,
            'copies': [leaf_path],
            'header': head,
            'stride': stride,
            'fields': [[f, o, m] for f, o, m in fields],
            'strings': table_strings(name, leaf, table),
        }

    # 3. SLPS_201.87 UI/menu/help/name-entry strings
    docs['code/slps.json'] = {
        'source': 'SLPS_201.87',
        'copies': ['SLPS_201.87'],
        'base': f'{EXE_BASE:x}',
        'strings': exe_strings(exe, table),
    }

    return docs


def write_docs(docs, force=False):
    written, skipped = 0, 0
    for rel, doc in sorted(docs.items()):
        path = OUT / rel
        if path.exists() and not force:
            skipped += 1
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
        written += 1
    return written, skipped


def main(args):
    force = '--force' in args
    docs = extract_all()
    written, skipped = write_docs(docs, force=force)
    total = sum(len(d['strings']) for d in docs.values())
    scn = sum(len(d['strings']) for k, d in docs.items() if k.startswith('scn/'))
    tbl_n = sum(len(d['strings']) for k, d in docs.items() if k.startswith('table/'))
    code_n = sum(len(d['strings']) for k, d in docs.items() if k.startswith('code/'))
    print(f'Extracted {len(docs)} files ({written} written, {skipped} skipped): '
          f'{total} strings (scn={scn}, table={tbl_n}, code={code_n})')


if __name__ == '__main__':
    main(sys.argv[1:])
