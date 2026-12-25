"""Find Shift-JIS (big-endian byte pairs) runs in the EXE and every archive leaf -> work/recon/textmap.tsv."""
import collections
import hashlib
import os

import dat

FILES = 'work/iso/files'
SKIP = (b'RWI ', b'VAGp', b'IECS', b'ANP ', b'\x16\x00\x00\x00', b'\x10\x00\x00\x00')  # pictures, sound, models
KANA = [(0x3040, 0x30ff), (0x4e00, 0x9fff), (0x3000, 0x303f), (0xff01, 0xff5e)]


def jp(pair):
    try:
        c = pair.decode('cp932')
    except UnicodeDecodeError:
        return ''
    return c if len(c) == 1 and any(a <= ord(c) <= b for a, b in KANA) else ''


def runs(blob, least=3):
    out = []
    for start in (0, 1):
        i, begin, cur = start, 0, ''
        while i < len(blob) - 1:
            c = jp(blob[i:i + 2])
            if c:
                begin = begin if cur else i
                cur += c
                i += 2
                continue
            # real words carry kana; kanji-only runs in binaries are mostly noise
            if len(cur) >= least and any('぀' <= k <= 'ヿ' for k in cur):
                out.append((begin, cur))
            cur = ''
            i += 2
        if len(cur) >= least:
            out.append((begin, cur))
    return sorted(out)


def leaves():
    yield 'SLPS', (), open(f'{FILES}/SLPS_201.87', 'rb').read()
    for name in ('SCENARIO', 'SYSTEM', 'BATTLE', 'EVENT', 'PCM', 'SOUND'):
        with open(f'{FILES}/{name}.DAT', 'rb') as f:
            data = f.read()
        for path, leaf in dat.walk(data):
            yield name, path, leaf


if __name__ == '__main__':
    os.makedirs('work/recon', exist_ok=True)
    seen, groups = set(), collections.defaultdict(lambda: [0, 0])
    with open('work/recon/textmap.tsv', 'w', encoding='utf-8') as out:
        for name, path, leaf in leaves():
            if leaf[:4] in SKIP:
                continue
            key = hashlib.sha1(leaf).digest()
            if key in seen:
                continue
            seen.add(key)
            found = runs(leaf)
            if not found:
                continue
            where = name + '/' + '.'.join(map(str, path))
            kind = name + ':' + leaf[:4].decode('latin1').encode('unicode_escape').decode()
            groups[kind][0] += 1
            groups[kind][1] += sum(len(s) for _, s in found)
            for at, s in found:
                out.write(f'{where}\t{at:#x}\t{s}\n')
    for kind, (n, chars) in sorted(groups.items()):
        print(kind, 'leaves', n, 'chars', chars)
