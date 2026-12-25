"""PSI3 scenario bytecode: tokenizer, identity rebuilder, and string helpers.

File header (16 bytes): 'PSI3', u32 total code end offset from file start, u32 0, u32 0.
Code starts at CODE_BASE = 0x10; jump operands (L) are relative to CODE_BASE, 4-byte aligned, low bit 0.
Ops 8 (BsmCodeFunc), 9 (EsmCodeFunc), 0xA (SsmCodeFunc) take a second u16 sub-opcode; others index PsiCodeFunc.

Operand signatures (verified against handler disassembly in SLPS_201.87 and all 351 SCENARIO.DAT scripts):
  w = u16
  E = reverse-Polish expression ending in u16 0 (1=aligned u32, 2=u16 reg, 3=u16 flag, 0x80..0x91=op)
  L = 4-byte-aligned u32 jump target relative to CODE_BASE
  S = null-terminated u16-aligned big-endian Shift-JIS string (ends at 0x0000)
"""
import struct
from dataclasses import dataclass

CODE_BASE = 0x10
SUB_OPS = (8, 9, 0xA)
TEXT_OPS = {
    '09/17': 'dialogue',
    '09/19': 'choice',
    '09/58': 'caption_name',
    '09/59': 'caption',
    '09/64': 'narration',
    '0a/14': 'char_base',
    '0a/62': 'char_rename',
}

OPS = {
    0x01: 'wwE',
    0x02: 'LE',
    0x03: 'L',
    0x0D: '',
    0x0E: 'L',
    0x0F: '',
    0x10: 'E',
    0x11: 'E',
    0x12: '',
    0x16: '',
    0x17: '',
    0x1F: 'E',
}
SUB = {
    8: {
        0x01: '', 0x02: '', 0x03: '', 0x04: 'EEE', 0x05: '', 0x06: '', 0x07: '',
        0x08: 'EE', 0x09: 'E', 0x0A: 'EEEE', 0x0B: 'EEEEE', 0x0C: 'EE', 0x0D: 'EE',
        0x0E: 'EE', 0x0F: 'EEE', 0x10: 'EEE', 0x11: 'EE', 0x12: 'EE', 0x13: 'EEE',
        0x14: 'EE', 0x15: 'EE', 0x16: '', 0x17: 'E', 0x18: 'EEE', 0x19: '',
        0x1A: 'EEEE', 0x1B: '', 0x1C: '', 0x1D: 'E', 0x1E: '', 0x1F: '',
        0x20: 'E', 0x21: '', 0x22: '', 0x23: '', 0x24: '', 0x25: 'E',
        0x26: 'E', 0x27: '', 0x28: 'E', 0x29: 'E',
    },
    9: {
        0x01: '', 0x02: '', 0x03: '', 0x04: 'E', 0x06: '', 0x07: '', 0x08: '',
        0x0B: '', 0x0C: '', 0x0D: '', 0x0E: '',
        0x10: 'E', 0x11: '', 0x12: 'EEE', 0x13: '', 0x14: '', 0x15: 'E', 0x16: '',
        0x17: 'S', 0x18: '', 0x19: 'SL', 0x1A: '',
        0x20: 'EEE', 0x21: 'EEEE', 0x22: 'EEEE', 0x23: 'E', 0x24: 'EE',
        0x25: 'EE', 0x26: 'E', 0x27: 'EE', 0x28: 'EEEE', 0x29: 'EEEE',
        0x2A: 'EEEEE', 0x2B: 'EEEEE', 0x2C: '', 0x2D: 'EEEE', 0x2E: '',
        0x30: 'E', 0x31: '', 0x32: 'E', 0x33: 'E', 0x34: 'E', 0x35: 'E',
        0x36: 'EE', 0x37: 'EE', 0x38: 'EEEE', 0x39: 'E', 0x3A: 'E', 0x3B: 'EEE',
        0x3D: 'E',
        0x40: 'EEE', 0x41: '', 0x42: '', 0x43: '', 0x44: 'EEEE', 0x45: '',
        0x46: '', 0x47: 'E',
        0x50: 'EEE', 0x51: '', 0x52: '',
        0x54: '', 0x55: '', 0x56: 'E',
        0x58: 'S', 0x59: 'S', 0x5A: '', 0x5B: '',
        0x60: '', 0x61: 'EE', 0x62: '', 0x63: '', 0x64: 'S', 0x65: '',
        0x66: '', 0x67: '', 0x68: '', 0x69: '', 0x6A: 'E', 0x6B: '',
    },
    0xA: {
        0x01: 'E', 0x02: 'EE', 0x03: 'E', 0x04: 'EE', 0x05: '',
        0x08: 'E', 0x09: 'EE', 0x0A: 'EE', 0x0B: 'EEE', 0x0C: 'EEE',
        0x0F: 'EE', 0x10: 'E', 0x11: '',
        0x12: 'EE', 0x13: 'E', 0x14: 'SEEEEEEEE', 0x15: 'EEEEEEE',
        0x16: 'EEEEEEE', 0x17: 'EE', 0x18: '', 0x19: '', 0x1A: 'EEE',
        0x1B: 'E', 0x1C: 'EEEEE', 0x1D: '', 0x1E: '', 0x1F: '',
        0x20: 'EE', 0x21: 'EE', 0x22: 'EE', 0x23: 'E', 0x24: '', 0x25: 'E',
        0x27: 'E', 0x28: '', 0x29: '', 0x2A: '', 0x2B: '', 0x2E: '', 0x2F: '',
        0x30: '', 0x31: 'EEEE', 0x32: '', 0x34: 'L', 0x35: 'E', 0x37: '',
        0x39: '', 0x3A: 'EEE', 0x3B: 'EE', 0x3C: 'EEEEE', 0x3D: 'EE',
        0x3E: 'E', 0x40: 'EEE', 0x41: '', 0x42: 'EEEEEEE', 0x44: 'E',
        0x45: 'E', 0x46: '', 0x47: 'E', 0x48: '', 0x49: 'EE', 0x4A: 'EEEEEE',
        0x4B: 'E', 0x4C: '', 0x50: '', 0x51: 'EEEEEEE', 0x52: '',
        0x58: 'E', 0x59: '', 0x5A: 'EE',
        0x60: 'EE', 0x61: 'E', 0x62: 'ES', 0x64: '',
    },
}


@dataclass
class Token:
    off: int
    op: int
    sub: int | None
    parts: list       # ('b', bytes) | ('a', bytes) aligned u32 | ('L', u32) label | ('S', bytes) string without NUL
    strings: tuple    # (str_bytes, ...)
    labels: tuple     # (raw_u32_label, ...)

    @property
    def key(self):
        return f'{self.op:02x}/{self.sub:02x}' if self.sub is not None else f'{self.op:02x}'


def _u16(b, p):
    return struct.unpack_from('<H', b, p)[0]


def header(b):
    if b[:4] != b'PSI3':
        raise ValueError('not a PSI3 script')
    return struct.unpack_from('<I', b, 4)[0]


def _expr(b, p, end, parts):
    start = p
    while True:
        if p + 2 > end:
            raise ValueError(f'expression past end at {p:#x} (from {start:#x})')
        item = _u16(b, p)
        parts.append(('b', b[p:p + 2]))
        p += 2
        if item == 0:
            return p
        if item == 1:
            if p & 3:
                p += 4 - (p & 3)
            parts.append(('a', b[p:p + 4]))
            p += 4
        elif item in (2, 3):
            parts.append(('b', b[p:p + 2]))
            p += 2
        elif item < 0x80 or item >= 0x92:
            raise ValueError(f'bad expression item {item:#x} at {p - 2:#x} (from {start:#x})')


def token_at(b, p, end):
    start = p
    op = _u16(b, p)
    p += 2
    sub = None
    if op in SUB_OPS:
        sub = _u16(b, p)
        p += 2
        sig = SUB[op].get(sub)
        if sig is None:
            raise KeyError(f'unknown op {op:02x}/{sub:02x} at {start:#x}')
    else:
        sig = OPS.get(op)
        if sig is None:
            raise KeyError(f'unknown op {op:02x} at {start:#x}')
    parts = [('b', b[start:p])]
    strings, labels = [], []
    for c in sig:
        if c == 'w':
            parts.append(('b', b[p:p + 2]))
            p += 2
        elif c == 'E':
            p = _expr(b, p, end, parts)
        elif c == 'L':
            if p & 3:
                p += 4 - (p & 3)
            val = struct.unpack_from('<I', b, p)[0]
            labels.append(val)
            parts.append(('L', val))
            p += 4
        elif c == 'S':
            sstart = p
            while True:
                if p + 2 > end:
                    raise ValueError(f'string past end at {sstart:#x}')
                w = _u16(b, p)
                p += 2
                if w == 0:
                    break
            raw = b[sstart:p - 2]
            strings.append(raw)
            parts.append(('S', raw))
    if p > end:
        raise ValueError(f'token {op:02x}/{sub} at {start:#x} ran past end {end:#x} (to {p:#x})')
    return Token(start, op, sub, parts, tuple(strings), tuple(labels)), p


def tokenize(b):
    """Return (tokens, end_offset) for a PSI3 script. Raises on unknown op or overrun."""
    end = header(b)
    if end > len(b):
        raise ValueError(f'header size {end:#x} exceeds file length {len(b):#x}')
    toks, p = [], CODE_BASE
    while p < end:
        t, p = token_at(b, p, end)
        toks.append(t)
    return toks, end


def rebuild(b, texts=None):
    """Rebuild a PSI3 script from its tokens.

    texts: optional {token_off: new_string_bytes} (bytes without trailing 00 00). A list instead of bytes is a page
    rewritten by tools/pages.py: [(op, sub, string or None), ...] replaces the token, an empty list drops it.
    Re-emits alignment padding, remaps every jump target, updates header end offset, and pads to 2048 bytes.
    """
    toks, end = tokenize(b)
    out = bytearray(b[:CODE_BASE])
    where, fixups = {}, []
    for t in toks:
        where[t.off] = len(out)
        new = texts.get(t.off) if texts else None
        if isinstance(new, list):
            for op, sub, raw in new:
                out += struct.pack('<2H', op, sub) + (b'' if raw is None else raw + b'\x00\x00')
            continue
        for kind, v in t.parts:
            if kind == 'b':
                out += v
            elif kind == 'S':
                sbytes = texts.get(t.off, v) if texts else v
                if len(sbytes) % 2:
                    raise ValueError(f'string at {t.off:#x} has odd byte length {len(sbytes)}')
                out += sbytes + b'\x00\x00'
            else:
                out += bytes(-len(out) & 3)
                if kind == 'L':
                    fixups.append((len(out), v))
                out += v if kind == 'a' else bytes(4)
    where[end] = len(out)
    for pos, target in fixups:
        low = target & 1
        tgt_off = (target & ~1) + CODE_BASE
        if tgt_off not in where:
            raise KeyError(f'jump target {target:#x} (file {tgt_off:#x}) not on a token boundary')
        struct.pack_into('<I', out, pos, (where[tgt_off] - CODE_BASE) | low)
    struct.pack_into('<I', out, 4, len(out))
    return bytes(out) + bytes(-len(out) % 2048)
