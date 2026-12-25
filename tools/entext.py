"""English text -> the build's 16-bit units (asm/text.asm), and its width in pixels.

encode('Hi!')     two Latin letters per unit, 00 fills an odd one
encode('②を')     macros ①-⑧ and Japanese characters keep their Shift-JIS code
singles('Reiji')  one letter per unit: names the player can edit letter by letter
"""
from functools import lru_cache
from pathlib import Path

import make_font
import tbl

ROOT = Path(__file__).resolve().parents[1]
MACROS = '①②③④⑤⑥⑦⑧'
KANJI = 27  # the widest a Japanese glyph advances


@lru_cache(None)
def table():
    return tbl.Table.load(ROOT / 'tbl/jp.tbl')


@lru_cache(None)
def advances():
    return make_font.advances()


def encode(text):
    out, half = bytearray(), False
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in make_font.CHARS:
            out.append(make_font.CHARS[ch])
            half = not half
            i += 1
            continue
        if half:
            out.append(0)
            half = False
        j = text.index('}', i) + 1 if ch == '{' and '}' in text[i:] else i + 1
        out += table().encode(text[i:j])
        i = j
    return bytes(out + b'\0' * half)


def singles(text):
    return b''.join(bytes([make_font.CHARS[ch], 0]) for ch in text)


def width(text, macros=None):
    """Pixels, as FontDecode draws it. macros: {'①': pixels}, else a macro counts as nothing."""
    adv, total, i = advances(), 0, 0
    while i < len(text):
        ch = text[i]
        if ch in adv:
            total += adv[ch]
        elif ch in MACROS:
            total += (macros or {}).get(ch, 0)
        elif ch == '{':
            i = text.index('}', i)
            total += KANJI
        else:
            total += 16 if ch in '　、。，．' else KANJI
        i += 1
    return total
