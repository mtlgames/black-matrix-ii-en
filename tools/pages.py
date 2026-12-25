"""Text pages: the lines of a script that are on screen together, with their speaker and room.

EsmMes (09/17) only queues a line; EsmMesDisp (09/18) shows the queue and waits for the button. So the English of a
page may have more or fewer lines than the Japanese, and can run on to an extra page: see `Page.free` and `layout`.
The English of a page is stored in the `en` of its first string, as running text; insert.py wraps it.
"""
import hashlib
import json
import os
import re
from dataclasses import astuple, dataclass
from functools import lru_cache
from pathlib import Path

import dat
import disc
import entext
import groups
import psi

ROOT = Path(__file__).resolve().parents[1]
SPEAKERS = dict(enumerate(  # name plates SYSTEM/24.5.11-24.5.14, eight each
    'ヴィディア ギルヴァイス ジーナローズ パージュ ユーニ フォレスター ディール フィリス '
    'リディエール アンジェラ ランガー ミルル マリアージュ サファエル エルラザク メルディエズ '
    '黒き羽の男 黒き羽の女 白き羽の男 白き羽の女 聖騎兵 聖騎士 聖騎兵隊長 オートマータ '
    '少女 筋肉質の男 ファウスト 予備 予備 予備 予備 ？'.split())) | {0x8740: '①'}
LINES = {'dialogue': 3, 'dialogue_battle': 3, 'caption': 2}
PAGED = (*LINES, 'narration', 'narration_side')
QUEUE = {'09/17': '09/18', '09/59': '09/5a', '09/64': '09/65'}  # line opcode -> the opcode that shows the queue
BREAK = '\\n'  # a forced line break, written as backslash + n in the English
# Widest value of a macro, in pixels: ① the hero's name (6 keys of the name screen), ② an item or a name,
# ⑧ a number of 4 digits.
MACROS = {'①': 6 * max(entext.advances()[c] for c in ''.join(groups.LATIN_GRID)), '②': 212,
          '⑧': 4 * max(entext.advances()[c] for c in '0123456789')}
JUMP, STOP =('03',), ('0d', '0f')
ADD_ENEMY = '0a/18'  # SsmCharAddEnemy: puts the unit of the last SsmCharBase on the map


@dataclass
class Page:
    ids: list           # string ids, in order
    group: str
    speaker: str
    lines: int          # most lines the English may have
    free: bool          # True: the English may run on to extra pages (the queue is empty before it and shown after it)
    jp: str = ''        # lines joined with a newline


def _args(token):
    return [int.from_bytes(v, 'little') for kind, v in token.parts if kind == 'a']


def _arg(token):
    return (_args(token) + [0])[0]


def _unit(token):
    """(face id, name) of a SsmCharBase."""
    args = _args(token)
    return args[2] if len(args) == 8 else None, token.strings[0].decode('shift_jis', 'replace')


def _enemies(toks):
    """Names of the units a script adds, in order: BsmBtlUnitLook counts them from 13."""
    out, name = [], ''
    for t in toks:
        if t.key == '0a/14':
            name = _unit(t)[1]
        elif t.key == ADD_ENEMY:
            out.append(name)
    return out


@lru_cache(None)
def _faces():
    """Face id -> unit name (the map letter dropped)."""
    blob, entries = _scenario()
    out = {4: 'リディエール', 7: 'パージュ', 8: 'ユーニ'}
    for off, size in entries:
        for t in psi.tokenize(blob[off:off + size])[0] if size else []:
            if t.key == '0a/14':
                face, name = _unit(t)
                if face is not None:
                    out.setdefault(face, name.rstrip('ＡＢＣＤＥＦＧＨ') or name)
    return out


def _pages(blob, names):
    """names: token offset -> string record."""
    toks = psi.tokenize(blob)[0]
    at = {t.off: k for k, t in enumerate(toks)}
    state = {}  # token index -> (speaker, lines already queued) carried there by a forward jump
    speaker, looked, queued, reached = '', '', 0, True
    enemies = _enemies(toks)
    out, k = [], 0

    def target(token):
        return at.get((token.labels[0] & ~1) + psi.CODE_BASE) if token.labels else None

    def shown_next(k, op):
        """True when the next opcode that matters from k on is `op`."""
        for _ in range(8):
            if k is None or k >= len(toks):
                return False
            if toks[k].key == op:
                return True
            if toks[k].key in JUMP:
                k = target(toks[k])
            elif toks[k].key == '01':
                k += 1
            else:
                return False
        return False

    while k < len(toks):
        t = toks[k]
        if k in state and (not reached or not speaker):
            speaker, queued = state[k]
        reached = True
        if t.key in QUEUE:
            j = k + 1
            while j < len(toks) and toks[j].key == t.key and j not in state:
                j += 1
            run = [names[x.off] for x in toks[k:j]]
            group = groups.of(run[0])
            free = t.key != '09/64' and queued == 0 and shown_next(j, QUEUE[t.key])
            limit = LINES[group] if free else len(run)
            out.append(Page([s['id'] for s in run], group, speaker, limit, free, '\n'.join(s['jp'] for s in run)))
            queued += j - k
            k = j
            continue
        if t.strings and t.off in names:
            s = names[t.off]
            out.append(Page([s['id']], groups.of(s), speaker if t.key == '09/19' else '', 1, False, s['jp']))
            if t.key == '09/58':
                speaker = s['jp']
        elif t.key == '09/15':
            speaker = SPEAKERS.get(_arg(t), '')
        elif t.key == '08/10':  # BsmBtlUnitLook: the camera turns to the unit that talks next
            side, unit = (_args(t) + [0, 0])[:2]
            looked = _faces().get(unit, '') if side else enemies[unit - 13] if 0 <= unit - 13 < len(enemies) else ''
        elif t.key == '09/12':
            speaker = looked
        elif t.key in ('09/16', '09/11', '09/13'):
            speaker = ''
        elif t.key in QUEUE.values():
            queued = 0
        for _ in t.labels:
            to = target(t)
            if to is not None and to > k:
                state.setdefault(to, (speaker, queued))
        reached = t.key not in JUMP + STOP
        k += 1
    return out


@lru_cache(None)
def _scenario():
    blob = disc.read('SCENARIO.DAT')
    return blob, dat.parse(blob)


def of(doc):
    """Pages of one file of script/."""
    if not doc['source'].startswith('SCENARIO/'):
        return [Page([s['id']], groups.of(s), '', 1, False, s['jp']) for s in doc['strings']]
    return [Page(*p) for p in _cached()[doc['source']]]


def _parse(doc):
    blob, entries = _scenario()
    off, size = entries[int(doc['source'].split('/')[1])]
    return _pages(blob[off:off + size], {int(s['id'].split(':')[1], 16): s for s in doc['strings']})


@lru_cache(None)
def _cached():
    """source -> pages of every script, kept in work/ (parsing them all takes 10 s+). The key covers all it depends
    on: the disc (always the dump of rom.sha1), this code, and the ids and Japanese of script/ (never edited)."""
    code = [ROOT / 'rom.sha1', groups.WINDOWS, *(ROOT / 'tools' / f'{n}.py' for n in ('pages', 'psi', 'groups', 'dat'))]
    key = hashlib.sha1(b''.join(p.read_bytes() for p in code)).hexdigest()
    path = ROOT / 'work/pages.json'
    if path.is_file():
        saved = json.loads(path.read_text('utf-8'))
        if saved['key'] == key:
            return saved['pages']
    docs = [json.loads(p.read_text('utf-8')) for p in sorted((ROOT / 'script/scn').glob('*.json'))]
    found = {d['source']: [astuple(p) for p in _parse(d)] for d in docs}
    path.parent.mkdir(exist_ok=True)
    part = path.with_suffix(f'.{os.getpid()}.tmp')  # several agents may get here at once
    part.write_text(json.dumps({'key': key, 'pages': found}, ensure_ascii=False), 'utf-8')
    os.replace(part, path)
    return found


def _wrap(text, px):
    """Lines of at most px, broken at spaces; a word wider than px stays whole (the width gate reports it)."""
    lines = []
    for part in text.split(BREAK):
        line = ''
        for word in part.split(' '):
            longer = f'{line} {word}' if line else word
            if line and entext.width(longer, MACROS) > px:
                lines.append(line)
                line = word
            else:
                line = longer
        lines.append(line)
    return lines


def _balance(text, px):
    """_wrap, narrowed as long as that adds no line, so that no short word is left alone on the last one."""
    best = _wrap(text, px)
    while len(best) > 1 and BREAK not in text and entext.width(best[-1], MACROS) * 3 < entext.width(best[0], MACROS):
        px -= 12
        tighter = _wrap(text, px)
        if len(tighter) != len(best):
            break
        best = tighter
    return best


def layout(text, px, lines, free):
    """English of a page -> [[line, ...], ...], one list per screen page. Text over the page's lines runs on to another
    page, cut after a sentence where one ends; when that isn't allowed (free is False) the page comes back too long and
    the gate reports it."""
    whole = _balance(text, px)
    if len(whole) <= lines or not free:
        return [whole]
    cuts = [m.end() for m in re.finditer(r'[.!?,]["\')]* ', text)] if BREAK not in text else []
    good = [c for c in cuts if len(_wrap(text[:c].strip(), px)) <= lines]
    ends = [c for c in good if text[:c].rstrip(' "\')')[-1] in '.!?']
    if good:
        cut = (ends or good)[-1]
        return [_balance(text[:cut].strip(), px)] + layout(text[cut:].strip(), px, lines, free)
    return [whole[:lines]] + layout(' '.join(whole[lines:]), px, lines, free)


def tokens(page, text, px):
    """{token offset: replacement} for psi.rebuild."""
    mes, disp = {'caption': (0x59, 0x5a), 'narration': (0x64, 0x65), 'narration_side': (0x64, 0x65)}.get(
        page.group, (0x17, 0x18))
    out = []
    for lines in layout(text, px, page.lines, page.free):
        if out:
            out.append((9, disp, None))
        out += [(9, mes, entext.encode(line)) for line in lines]
    offs = [int(i.split(':')[1], 16) for i in page.ids]
    return {offs[0]: out} | {off: [] for off in offs[1:]}
