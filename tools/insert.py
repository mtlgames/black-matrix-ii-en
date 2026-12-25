"""Put English text, the Latin font and the text engine into the unpacked disc files (called by build.py).

text modes: en      the `en` fields of script/ (untranslated lines stay Japanese)
            marker  every line replaced by "[id] The quick brown fox..." cut to its box (docs/boxes.tsv)
            ruler   every line replaced by a digit ruler, 11 px a digit, to measure a box
            torture every dialogue line replaced by one third of the character set
"""
import itertools
import json
import os
import struct
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import dat
import entext
import groups
import pages
import psi

ROOT = Path(__file__).resolve().parents[1]
ARMIPS = ROOT / 'tools/armips' / ('armips.exe' if os.name == 'nt' else 'armips')
FONT_BYTES = 0x88 + 1648 * 108  # the font file without its sector padding
EXE_BASE = 0xfff80
HERO_AT, HERO_ROOM = 0x1afef0, 32  # asm/text.asm
NAME_BYTES = 14  # StatUnit and EsmNameCode copy 16 bytes, end mark included
POOL_REF = b'\x7f\x01'
POOL_MAX = 0x40000 - 0x1c - 1776 * 108  # FontInit's buffer (asm/text.asm)
SCRIPT_MAX = 0x20000  # PsiInit's buffers (asm/text.asm)
TORTURE = (  # each fits the event window; any three lines in a row show every printable character and double spaces
    '!"#$%&\'()*+,-./  0123456789  :;<=>?@é[]',
    'ABCDEFGHIJKLM  NOPQRSTUVWXYZ',
    'abcdefghijklmnopqrstuvwxyz{|}~“”‘’\\^_`',
)
MAP_LETTERS ='ＡＢＣＤＥＦＧＨ'
FOX = 'The quick brown fox jumps over the lazy dog and runs away. '


class Pool:
    """Strings too long for their slot, stored behind the font. Equal strings share one copy."""

    def __init__(self):
        self.data, self.at = bytearray(2), {}  # offset 0 would read as an end mark: leave it empty

    def ref(self, raw):
        if raw not in self.at:
            self.at[raw] = len(self.data) // 2
            self.data += raw + b'\0\0'
        return POOL_REF + struct.pack('<H', self.at[raw])


def scripts():
    """Every file of script/ as (path, parsed JSON)."""
    for path in sorted((ROOT / 'script').glob('*/*.json')):
        yield path, json.loads(path.read_text('utf-8'))


def chooser(mode):
    budget = groups.budgets() if mode == 'marker' else {}

    advance = entext.advances()
    ruler = '0123456789' * 6

    def fit(text, px):
        """The start of plain Latin text that is at most px wide."""
        for i, ch in enumerate(text):
            px -= advance[ch]
            if px < 0:
                return text[:i]
        return text
    ruler = fit(ruler, 508)

    torture = itertools.cycle(TORTURE)

    def choose(s):
        group = groups.of(s)
        if mode == 'en' or group in groups.FIXED:
            return s['en'] or groups.FIXED_EN.get(s['id'], '')
        if mode == 'ruler':
            return ruler
        if mode == 'torture':
            return next(torture) if group == 'dialogue' else s['en']
        tag = s['id'].split(':', 1)
        tag = f"[{tag[0].lstrip('s0') if tag[0][1:].isdigit() else tag[0][:3]}:{tag[1].lstrip('0')}] "
        if group == 'char_base' and s['jp'][-1] in MAP_LETTERS:  # "Soldier A": the letter is on the turn-order icons too
            letter = 'ABCDEFGH'[MAP_LETTERS.index(s['jp'][-1])]
            return fit(tag + FOX, budget.get(group, 508) - 20).rstrip() + ' ' + letter
        return fit(tag + FOX * 2, budget.get(group, 508)).rstrip()
    return choose


def put(blob, off, room, raw, pool):
    """Write raw + 0000 at off; when it doesn't fit in `room` bytes, a reference into the pool."""
    if len(raw) + 2 > room:
        raw = pool.ref(raw)
        assert len(raw) + 2 <= room, f'no room for a pool reference at {off:#x}'
    blob[off:off + room] = raw + bytes(room - len(raw))


def unit_name(jp, en, pool):
    """A unit name for its 16-byte field. The map letter (last character A-H) keeps the code the game compares."""
    letter = b''
    if jp[-1] in MAP_LETTERS and en.endswith('ABCDEFGH'[MAP_LETTERS.index(jp[-1])]):
        letter, en = entext.table().encode(jp[-1]), en[:-1]
    raw = entext.encode(en)
    return (raw if len(raw + letter) <= NAME_BYTES else pool.ref(raw)) + letter


def skill_need(en, pool):
    """Exactly 14 bytes: ItemGetSkillComment copies 14 and puts the level digit behind them."""
    if len(en) <= NAME_BYTES:
        return entext.encode(en.ljust(NAME_BYTES))
    return pool.ref(entext.encode(en[:-10])) + entext.encode(en[-10:])


def exe_rooms(strings):
    """addr -> bytes free for it: its own text, terminator and the zero padding up to 8-byte alignment."""
    return {int(s['addr'], 16): (s['len'] + 2 + 7) & ~7 if s['kind'] != 'grid' else s['len'] + 2 for s in strings}


def apply(files, mode='en'):
    files = Path(files)
    choose, pool, jobs, budget = chooser(mode), Pool(), [], groups.budgets()
    scn = dat.unpack((files / 'SCENARIO.DAT').read_bytes())
    system = dat.unpack((files / 'SYSTEM.DAT').read_bytes())
    exe_path = files / 'SLPS_201.87'
    exe = bytearray(exe_path.read_bytes())
    for path, doc in scripts():
        kind = path.parent.name
        new, paged = {}, set()
        if mode == 'en' and kind == 'scn':  # dialogue, captions and narration are written page by page (pages.py)
            en = {s['id']: s['en'] for s in doc['strings']}
            for page in pages.of(doc):
                if page.group in pages.PAGED and en[page.ids[0]]:
                    new |= {f'{path.stem}:{off:x}': raw
                            for off, raw in pages.tokens(page, en[page.ids[0]], budget[page.group]).items()}
                    paged.update(page.ids)
        for s in doc['strings']:
            text = choose(s)
            group = groups.of(s)
            if not text or s['id'] in paged:
                continue
            if group == 'grid' or s['id'] == groups.HERO:
                new[s['id']] = entext.singles(text)
            elif group in ('char_base', 'char_rename'):
                new[s['id']] = unit_name(s['jp'], text, pool)
            elif group == 'skill_need':
                new[s['id']] = skill_need(text, pool)
            else:
                new[s['id']] = entext.encode(text)
                if group == 'caption_name' and len(new[s['id']]) > NAME_BYTES - 2:  # the game adds a colon
                    new[s['id']] = pool.ref(new[s['id']])
        if kind == 'scn':
            texts = {int(i.split(':')[1], 16): raw for i, raw in new.items()}
            copies = [int(copy.split('/')[1]) for copy in doc['copies']]
            if texts:
                jobs.append((copies, scn[1][copies[0]], texts))  # the copies are byte-identical
        elif kind == 'table':
            a, b, c = (int(x) for x in doc['source'].split('/')[1].split('.'))
            leaf = bytearray(system[1][a][1][b][1][c])
            for s in doc['strings']:
                if s['id'] in new:
                    put(leaf, s['off'], s['max'], new[s['id']], pool)
            system[1][a][1][b][1][c] = bytes(leaf)
        else:
            rooms = exe_rooms(doc['strings'])
            for s in doc['strings']:
                if s['id'] == groups.HERO:
                    put(exe, HERO_AT - EXE_BASE, HERO_ROOM, new[s['id']], pool)
                elif s['id'] in new:
                    addr = int(s['addr'], 16)
                    off, room = addr - EXE_BASE, rooms[addr]
                    assert not any(exe[off + s['len']:off + room]), f"{s['id']}: its padding is in use"
                    raw = new[s['id']]
                    # Both groups are glued from pieces: range copies exactly 4 bytes, save_point has a 36-byte buffer.
                    if groups.of(s) == 'range' or groups.of(s) == 'save_point' and len(raw) > 4:
                        raw = pool.ref(raw)
                    put(exe, off, room, raw, pool)
    with ProcessPoolExecutor() as workers:
        done = workers.map(psi.rebuild, [j[1] for j in jobs], [j[2] for j in jobs], chunksize=4)
        for (copies, _, _), blob in zip(jobs, done):
            assert len(blob) <= SCRIPT_MAX, f'script {copies[0]}: larger than the script buffer'
            for n in copies:
                scn[1][n] = blob
    assert len(pool.data) <= POOL_MAX,f'text pool full: {len(pool.data)} > {POOL_MAX}'
    font = system[1][0][:FONT_BYTES]
    system[1][0] = font + (ROOT / 'asm/latin.bin').read_bytes() + bytes(pool.data)
    (files / 'SCENARIO.DAT').write_bytes(dat.build(scn))
    (files / 'SYSTEM.DAT').write_bytes(dat.build(system))
    exe_path.write_bytes(exe)
    subprocess.run([str(ARMIPS), str(ROOT / 'asm/text.asm'), '-root', str(ROOT), '-erroronwarning',
                    '-strequ', 'EXE_IN', str(exe_path), '-strequ', 'EXE_OUT', str(files / 'patched.elf')], check=True)
    os.replace(files / 'patched.elf', exe_path)
    print(f'text mode {mode}; pool {len(pool.data)} of {POOL_MAX} bytes')
