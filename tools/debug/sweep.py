"""Text sweep: shows every dialogue, choice, caption and narration box of SCENARIO.DAT in the game's own windows.

`python -X utf8 tools/debug/sweep.py [--only 34,312] [--jobs 8]`
Reads the scripts from the built disc, keeps only their text ops (every branch, in file order), and plays them with
sweep.lua from a warm state of that build. Results, by block of scripts, resumable (a block whose scripts, font and
engine didn't change is skipped):
  work/qa/sweep/<block>/boxes.json   every box: script, kind, speaker, string ids, shot
  work/qa/sweep/<block>/crops/*.png  the box, cut from the frame
  work/qa/cover/sweep/<block>/log.txt  "TEXT <address>" of every string in a shot box, for textcover.py
  build/strings.tsv                  id and address (script << 20 | offset in the built script) of every script string
Exit 1 unless every box was shot. Portraits, backdrops and voices are left out: tools/debug/tour.py shows the scenes.
"""
import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'tools'))

import dat  # noqa: E402
import disc  # noqa: E402
import groups  # noqa: E402
import insert  # noqa: E402
import pages  # noqa: E402
import psi  # noqa: E402
import sheets  # noqa: E402
import warm  # noqa: E402
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / 'scripts'))
from pool import run_cmd, run_pool  # noqa: E402

if os.name == 'nt':  # same text as the software renderer (compared), about 3x faster
    os.environ.setdefault('EMU_PS2_RENDERER', 'dx11')
CUE = ROOT / 'build/black_matrix_ii_en.cue'
OUT = ROOT / 'work/qa/sweep'
COVER = ROOT / 'work/qa/cover/sweep'
BLOB_MAX, BLOB_BOXES, BLOCK_BOXES = 0x18000, 300, 900
CHANGE = struct.pack('<2H', 0x10, 1), struct.pack('<IH', 29, 0)  # PsiChange 29, operand on a 4-byte boundary


def built_ids(blob, doc, built, budget):
    """Offset in the built script -> id of the page or string of script/ it shows."""
    en = {s['id']: s['en'] for s in doc['strings']}
    stem = doc['strings'][0]['id'].split(':')[0]
    ids = {int(s['id'].split(':')[1], 16): s['id'] for s in doc['strings']}
    runs = {}  # original offset -> (tokens in the build, id)
    for page in pages.of(doc):
        if page.group in pages.PAGED and en[page.ids[0]]:
            for off, new in pages.tokens(page, en[page.ids[0]], budget[page.group]).items():
                runs[off] = len(new), page.ids[0]
    out, new = {}, iter(psi.tokenize(built)[0])
    for t in psi.tokenize(blob)[0]:
        count, sid = runs.get(t.off, (1, ids.get(t.off)))
        for _ in range(count):
            token = next(new)
            if token.strings:
                assert sid, f'{stem}: text without an id at {t.off:#x}'
                out[token.off] = sid
            elif t.off not in runs:
                assert token.key == t.key, f'{stem}: {token.key} for {t.key} at {t.off:#x}'
    assert next(new, None) is None
    return out


class Blob:
    """A straight-line script of text ops."""

    def __init__(self):
        self.code, self.boxes = bytearray(b'PSI3' + bytes(12)), []
        self.window = self.last = None  # the open window's token
        self.battle = self.name = self.caption = self.narration = False
        self.lines, self.choices = [], []  # built offsets of the queued strings

    def op(self, sub):
        self.code += struct.pack('<2H', 9, sub)

    def token(self, t):
        for kind, v in t.parts:
            if kind == 'b':
                self.code += v
            elif kind == 'S':
                self.code += v + b'\0\0'
            else:
                self.code += bytes(-len(self.code) & 3)
                if kind == 'L':
                    self.choices.append(len(self.code))
                self.code += v if kind == 'a' else bytes(4)

    def show(self, sub, kind, speaker=''):
        self.op(sub)
        if self.lines:
            self.boxes.append({'pc': len(self.code), 'kind': kind, 'speaker': speaker, 'strings': self.lines})
        self.lines = []

    def close(self):
        if self.lines and self.window:
            self.show(0x18, 'dialogue')
        if self.name:
            self.op(0x16)
        if self.window:
            self.op(0x13 if self.window.key == '09/12' else 0x11)
        if self.caption:
            self.op(0x5b)
        if self.narration:
            if self.lines:
                self.show(0x66, 'narration')
                self.op(0x68)
            self.op(0x69)
        self.window, self.name, self.caption, self.narration = None, False, False, False

    def open(self, t):
        self.close()
        if (t.key == '09/12') != self.battle:
            self.battle = not self.battle
            self.op(0x0d if self.battle else 0x0b)
        self.token(t)
        self.window = self.last = t

    def script(self, number, built, default):
        """Append the text ops of one built script."""
        self.last, speaker = default, ''
        for t in psi.tokenize(built)[0]:
            where = number << 20 | t.off
            kind = 'dialogue_battle' if self.window and self.window.key == '09/12' else 'dialogue'
            if t.key in ('09/10', '09/12'):
                self.open(t)
                speaker = ''
            elif t.key in ('09/11', '09/13'):
                self.close()
            elif t.key == '09/15':
                if not self.window:
                    self.open(self.last)
                if self.name:
                    self.op(0x16)
                self.token(t)
                self.name, speaker = True, pages.SPEAKERS.get(pages._arg(t), '')
            elif t.key == '09/16' and self.name:
                self.op(0x16)
                self.name, speaker = False, ''
            elif t.key == '09/17':
                if not self.window:
                    self.open(self.last)
                self.token(t)
                self.lines.append(where)
            elif t.key == '09/18' and self.lines and self.window:
                self.show(0x18, kind, speaker)
            elif t.key == '03' and self.lines and self.window and not self.choices:  # the other branch has its own lines
                self.show(0x18, kind, speaker)
            elif t.key == '09/19':
                if not self.window:
                    self.open(self.last)
                self.token(t)
                self.lines.append(where)
            elif t.key == '09/1a' and self.choices:
                self.show(0x1a, 'choice', speaker)
                self.code += bytes(-len(self.code) & 3)
                here = len(self.code) - psi.CODE_BASE
                for at in self.choices:
                    struct.pack_into('<I', self.code, at, here)
                self.choices = []
            elif t.key == '09/58':
                self.close()
                self.token(t)
                self.lines.append(where)
                self.caption = True
            elif t.key == '09/59':
                self.token(t)
                self.lines.append(where)
                self.caption = True
            elif t.key == '09/5a' and self.lines:
                self.show(0x5a, 'caption')
            elif t.key == '09/60':
                self.close()
                self.token(t)
                self.narration = True
            elif t.key in ('09/61', '09/62', '09/63', '09/64', '09/65', '09/67'):
                if not self.narration:
                    self.close()
                    self.op(0x60)
                    self.narration = True
                self.token(t)
                if t.strings:
                    self.lines.append(where)
            elif t.key == '09/68' and self.narration and self.lines:
                self.show(0x66, 'narration')
                self.op(0x68)
        self.close()

    def finish(self):
        """The script with its ending: back to event mode, load the next one."""
        code = self.code + (struct.pack('<4H', 9, 0x0e, 9, 0x0b) if self.battle else b'')
        code += CHANGE[0] + bytes(-len(code) - 4 & 3) + CHANGE[1]
        struct.pack_into('<I', code, 4, len(code))
        return bytes(code + bytes(-len(code) & 3))


def blocks(only=None):
    """[(name, [Blob, ...])] and {address: string id} of the built disc."""
    built = disc.read('SCENARIO.DAT', CUE.with_suffix('.bin'))
    entries = dat.parse(built)
    original, before = pages._scenario()
    budget = groups.budgets()
    default = next(t for t in psi.tokenize(original[slice(before[34][0], sum(before[34]))])[0] if t.key == '09/10')
    ids, out, blob, chunk = {}, [], Blob(), []

    def flush(force=False):
        nonlocal blob, chunk
        if blob.boxes and (force or len(blob.code) > BLOB_MAX or len(blob.boxes) >= BLOB_BOXES):
            chunk.append(blob)
            blob = Blob()
        if chunk and (force or sum(len(b.boxes) for b in chunk) >= BLOCK_BOXES):
            out.append((f'b{len(out):03d}', chunk))
            chunk = []

    for path, doc in insert.scripts():
        if path.parent.name != 'scn':
            continue
        number = int(doc['source'].split('/')[1])
        off, size = entries[number]
        code = built[off:off + size]
        old, length = before[number]
        found = built_ids(original[old:old + length], doc, code, budget)
        ids |= {number << 20 | at: sid for at, sid in found.items()}
        if only and number not in only:
            continue
        blob.script(number, code, default)
        flush()
    flush(True)
    return out, ids


def play(name, chunk):
    """Play one block, cut the shots, write its log. Returns the number of boxes without a shot."""
    dest = OUT / name
    shutil.rmtree(dest, ignore_errors=True)
    (dest / 'crops').mkdir(parents=True)
    codes = [b.finish() for b in chunk]
    (dest / 'blobs.bin').write_bytes(b''.join(struct.pack('<I', len(c)) + c for c in codes))
    base = OUT.parent / f'warm-{CUE.stem}.p2s'
    rel = (dest / 'blobs.bin').relative_to(ROOT).as_posix()
    run_cmd([*warm.EMU, str(CUE), '--out', str(dest), '--state-in', str(base), '--script', warm.WARP,
             '--script', 'tools/debug/sweep.lua', '--var', "SCENE='B01AX'", '--var', 'WARM=1', '--var', 'VIEW=1',
             '--var', f'BLOBS=[[{rel}]]', '--frames', '400000'], dest / 'run.log', timeout=3600)
    from PIL import Image
    boxes, shown = [], []
    for n, blob in enumerate(chunk, 1):
        for box in blob.boxes:
            shot = dest / f'{n:03d}_{box["pc"]:05x}.png'
            box = box | {'shot': shot.name if shot.is_file() else ''}
            if box['shot']:
                frame = Image.open(shot).convert('RGB')
                left, top, right, bottom = frame.getbbox() or (0, 0, 16, 16)  # nothing but the box on black
                frame.crop((left - 8, top - 8, right + 8, bottom + 8)).save(dest / 'crops' / shot.name)
                shot.unlink()
                shown += box['strings']
            boxes.append(box)
    (dest / 'boxes.json').write_text(json.dumps(boxes, ensure_ascii=False, indent=0), 'utf-8')
    cover = COVER / name
    cover.mkdir(parents=True, exist_ok=True)
    (cover / 'log.txt').write_text(''.join(f'TEXT {a:x}\n' for a in shown), 'utf-8')
    missing = sum(not b['shot'] for b in boxes)
    print(name, len(boxes), 'boxes', missing, 'missing', flush=True)
    return missing


def review_sheets(names):
    """Every different box picture, in play order, on sheets in work/qa/tour/text/."""
    out, seen = OUT.parent / 'tour/text', set()
    for old in out.glob('*.png'):
        old.unlink()
    from PIL import Image
    for name in names:
        cells = []
        for box in json.loads((OUT / name / 'boxes.json').read_text('utf-8')):
            image = Image.open(OUT / name / 'crops' / box['shot'])
            look = hashlib.sha1(image.tobytes()).digest()
            if look not in seen:
                seen.add(look)
                script, offset = divmod(box['strings'][0], 1 << 20)
                cells.append((f's{script:04d}:{offset:05x} {box["speaker"] if box["speaker"].isascii() else ""}', image))
        sheets.pack(cells, out / name)
    print(len(seen), 'different boxes on', len(list(out.glob('*.png'))), 'sheets')


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--only', help='script numbers, comma separated (a trial: block names then differ from a full run)')
    ap.add_argument('--jobs', type=int, default=8)
    a = ap.parse_args()
    only = {int(n) for n in a.only.split(',')} if a.only else None
    global OUT, COVER
    if only:
        OUT, COVER = ROOT / 'work/qa/sweep_trial', ROOT / 'work/qa/sweep_trial/cover'
    todo, ids = blocks(only)
    if not only:
        (ROOT / 'build/strings.tsv').write_text(''.join(f'{sid}@{a:x}\t{a:x}\n' for a, sid in sorted(ids.items())), 'utf-8')
        COVER.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'build/strings.tsv', COVER / 'strings.tsv')
    warm.base(CUE, OUT.parent)
    # the font and, as built, the code from the message boxes (Esm*) to the font and window code (Font*, Mes*)
    exe = disc.read('SLPS_201.87', CUE.with_suffix('.bin'))
    engine = (ROOT / 'asm/latin.bin').read_bytes() + exe[0x195000 - insert.EXE_BASE:0x1b2000 - insert.EXE_BASE]
    keys = {n: hashlib.sha1(engine + b''.join(bytes(b.code) for b in chunk)).hexdigest() for n, chunk in todo}
    print(f'{len(todo)} blocks, {sum(len(b.boxes) for _, c in todo for b in c)} boxes', flush=True)
    chunks = dict(todo)
    results = run_pool(list(chunks), lambda n: play(n, chunks[n]), workers=a.jobs, key=keys.get,
                       marker=lambda n: OUT / n / 'done')
    bad = [n for n, r in results.items() if r.startswith('FAIL')]
    if not bad and not only:
        review_sheets(list(chunks))
    print('incomplete:' if bad else 'every box shown', *bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
