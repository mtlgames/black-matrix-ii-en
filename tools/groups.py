"""Which box each string is drawn in: the `group` column of docs/boxes.tsv.

Scripts: the string's kind (psi.TEXT_OPS). SYSTEM tables: <table>_<field>. EXE: by address, from the function that
draws it (traced with tools/callers.py).
"""
import json
from functools import lru_cache
from pathlib import Path

import dat
import disc
import psi

ROOT = Path(__file__).resolve().parents[1]
BOXES = ROOT / 'docs/boxes.tsv'
WINDOWS = ROOT / 'tbl/windows.tsv'

EXE = [  # first address, last address, group
    (0x2b5a20, 0x2b5a20, 'skill_need'),       # ItemGetSkillComment
    (0x2bd9c0, 0x2bdad0, 'message'),          # OnMessageBox / SeleceBox: save, load, clear data
    (0x2bdb98, 0x2bdb98, 'name'),
    (0x2bf200, 0x2bf248, 'icon'),             # icon.sys title, read by the PS2 browser: must stay Shift-JIS
    (0x2bf3c8, 0x2bf3c8, 'name'),
    (0x2bf6e0, 0x2bf6e0, 'message'),
    (0x2bf710, 0x2bf730, 'yes_no'),           # memory card slot 1 / 2: options in the same bar as yes / no
    (0x2bf750, 0x2bfaf0, 'message'),
    (0x2bfb10, 0x2bfbd0, 'save_point'),       # saloMakeSavePointName
    (0x2bfe10, 0x2bfe90, 'message'),
    (0x2bfeb0, 0x2c0170, 'school_help'),      # statViewCommentWin
    (0x2c0188, 0x2c02c0, 'digit'),
    (0x2c02d0, 0x2c02d0, 'equip_none'),       # statMakeEquNameList
    (0x2c02e8, 0x2c03b0, 'history_right'),
    (0x2c03c0, 0x2c0448, 'history_left'),
    (0x2c04a0, 0x2c04e8, 'range'),            # statMakeMagicAreaMes
    (0x2c0568, 0x2c05a0, 'enemy_letter'),     # StatAddEnemy: suffix of a unit name
    (0x2c05a8, 0x2c05d8, 'school_name'),
    (0x2c05e0, 0x2c05f8, 'name'),
    (0x2c0910, 0x2c09a0, 'message'),
    (0x2c09b8, 0x2c0a00, 'digit'),
    (0x2c0d48, 0x2c0d50, 'yes_no'),
    (0x2c0d60, 0x2c1310, 'help'),             # HelpMesBox
    (0x2c1430, 0x2c1430, 'yes_no'),
    (0x2c1a00, 0x2c1a50, 'battle_command'),   # BtlMesDsp
    (0x2c1a60, 0x2c1ab0, 'message'),
    (0x2c1ad0, 0x2c1b80, 'battle_report'),    # BtlMesMgr
    (0x2c2390, 0x2c2430, 'cult_result'),      # CultMain
    (0x2c2470, 0x2c2b60, 'message'),          # shop, level up, name entry
    (0x2c2c10, 0x2c2d50, 'config_help'),      # cnfgViewMes
]
# Never a marker. icon: read by the PS2 browser. enemy_letter: StatAddEnemy compares it with the last character of a
# unit name (map letter A-H), so both stay Shift-JIS. name: the hero's default name, edited letter by letter.
# unused: weapon and armor descriptions, which the game never shows (ItemGetComment2 returns none for both types).
FIXED = {'icon', 'digit', 'grid', 'enemy_letter', 'name', 'unused'}
HERO = 'slps:002bf3c8'

LATIN_GRID = ('ABCDEabcde', 'FGHIJfghij', 'KLMNOklmno', 'PQRSTpqrst', 'UVWXYuvwxy', 'Z    z    ', '12345(){}<',
              '67890+=%&>', "-.,'!?:/@#")
# The three pages of the name-entry screen show the same Latin keys.
FIXED_EN = {f'slps:{base + 22 * row:08x}': keys
            for base in (0x2b7370, 0x2b7440, 0x2b7510) for row, keys in enumerate(LATIN_GRID)} | {HERO: 'Reiji'}


@lru_cache(None)
def windows():
    """Line id -> group, for the lines whose window isn't the usual one of their kind (tbl/windows.tsv)."""
    return dict(ln.split('\t') for ln in WINDOWS.read_text('utf-8').splitlines() if ln[0] != '#')


def find_windows(blob):
    """Token offset -> group, from the last window opcode before each line (scripts run top to bottom between jumps)."""
    out, battle, x = {}, False, 0
    for t in psi.tokenize(blob)[0]:
        consts = [int.from_bytes(v, 'little') for kind, v in t.parts if kind == 'a']
        if t.key in ('09/10', '09/12'):  # EsmWinDisp, EsmBtlWinDisp
            battle = t.key == '09/12'
        elif t.key == '09/61':  # EsmNarrationPos
            x = consts[0]
        elif t.key in ('09/60', '09/68'):  # EsmNarrationStart, Clear
            x = 0
        elif t.key == '09/17' and battle:
            out[t.off] = 'dialogue_battle'
        elif t.key == '09/64' and x:
            out[t.off] = 'narration_side'
    return out


def write_windows():
    blob = disc.read('SCENARIO.DAT')
    entries = dat.parse(blob)
    lines = ['# Lines drawn in another window than their kind says. Made by `python -X utf8 tools/groups.py`']
    for path in sorted((ROOT / 'script/scn').glob('*.json')):
        doc = json.loads(path.read_text('utf-8'))
        off, size = entries[int(doc['source'].split('/')[1])]
        found = find_windows(blob[off:off + size])
        for s in doc['strings']:
            group = found.get(int(s['id'].split(':')[1], 16))
            if group:
                lines.append(f"{s['id']}\t{group}")
    WINDOWS.write_text('\n'.join(lines) + '\n', 'utf-8', newline='\n')
    print(WINDOWS.name, len(lines) - 1, 'lines')


def of(s):
    """Group of one string record from script/."""
    if 'op' in s:
        return windows().get(s['id'], s['kind'])
    if 'field' in s:
        table = s['id'].split(':')[0]
        return 'unused' if table in ('weapon', 'armor') and s['field'] != 'name' else f"{table}_{s['field']}"
    if s['kind'] == 'grid':
        return 'grid'
    addr = int(s['addr'], 16)
    for lo, hi, group in EXE:
        if lo <= addr <= hi:
            return group
    raise KeyError(f"no box group for {s['id']}")


def rows():
    """docs/boxes.tsv as dicts."""
    if not BOXES.is_file():
        return []
    lines = [ln.split('\t') for ln in BOXES.read_text('utf-8').splitlines() if ln and not ln.startswith('#')]
    return [dict(zip(('group', 'wrap', 'line_max', 'shot', 'note'), ln)) for ln in lines]


def budgets():
    """group -> widest line in pixels."""
    return {r['group']: int(r['line_max']) for r in rows()}


if __name__ == '__main__':
    write_windows()
