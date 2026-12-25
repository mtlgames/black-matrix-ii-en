"""Width gate: every English line against its box in docs/boxes.tsv, in pixels.

`python -X utf8 tools/lint_text.py` -> work/text.tsv (id, group, jp, en) for the skill's boxes.py, which it runs too
(every group needs a measured box and its shot). Exits 1 on any problem.
"""
import subprocess
import sys

import entext
import groups
import insert
import pages
from skill import SKILL

ROOT = groups.ROOT
MACROS = pages.MACROS
NO = ('slps:002c0d50', 'slps:002c1430')  # SeleceBox compares its second option with the second of these


def records():
    """Every string that is translated: (id, group, jp, en). Pages (tools/pages.py) come out as the lines the build
    writes, a line the Japanese didn't have as `id+n`."""
    budget = groups.budgets()
    for _, doc in insert.scripts():
        strings = {s['id']: s for s in doc['strings']}
        for page in pages.of(doc):
            s = strings[page.ids[0]]
            if page.group in groups.FIXED:
                continue
            if page.group not in pages.PAGED or not s['en']:
                yield from ((i, page.group, strings[i]['jp'], strings[i]['en']) for i in page.ids)
                continue
            lines = sum(pages.layout(s['en'], budget[page.group], page.lines, page.free), [])
            for n in range(max(len(lines), len(page.ids))):
                known = n < len(page.ids)
                yield (page.ids[n] if known else f'{s["id"]}+{n}', page.group, strings[page.ids[n]]['jp'] if known else '',
                       lines[n] if n < len(lines) else '')


def problems(rows, budgets):
    en = {i: text for i, _, _, text in rows}
    for i, group, _, text in rows:
        if not text or group == 'save_point':
            continue
        try:
            px = entext.width(text, MACROS)
            entext.encode(text)
        except (KeyError, ValueError) as err:
            yield f'{i} [{group}]: no code for {err}: {text}'
            continue
        if px > budgets.get(group, 0):
            yield f'{i} [{group}]: {px} px, the box holds {budgets.get(group, 0)}: {text}'
    if en[NO[0]] != en[NO[1]]:
        yield f'{NO[0]} and {NO[1]} must be the same word'
    point = {i[-6:]: entext.width(text) for i, group, _, text in rows if group == 'save_point' and text}
    if len(point) < 23:
        return  # not translated yet
    numeral = max(px for addr, px in point.items() if addr < '2bfb60')
    digit = max(px for addr, px in point.items() if '2bfb60' <= addr < '2bfba8')
    px = point['2bfba8'] + numeral + max(point['2bfbb8'], point['2bfbc8'] + digit)
    if px > budgets['save_point']:
        yield f'save point name: {px} px joined, the box holds {budgets["save_point"]}'


def main():
    rows, budgets = list(records()), groups.budgets()
    out = ROOT / 'work/text.tsv'
    out.parent.mkdir(exist_ok=True)
    out.write_text('\n'.join('\t'.join(r) for r in rows) + '\n', 'utf-8', newline='\n')
    bad = list(problems(rows, budgets))
    print('\n'.join(bad[:50]))
    print(f'{len(rows)} strings, {sum(bool(r[3]) for r in rows)} in English, {len(bad)} problems')
    if not (ROOT / 'work/qa/shots').is_dir():  # a fresh clone: the proof shots are game images, not in git
        print('boxes.py skipped: no work/qa/shots (test_every_group_has_a_box still checks the rows)')
        return 1 if bad else 0
    gate = subprocess.run([sys.executable, '-X', 'utf8', f'{SKILL}/scripts/boxes.py', str(out), str(groups.BOXES),
                           '--root', str(ROOT)])
    return 1 if bad or gate.returncode else 0


if __name__ == '__main__':
    sys.exit(main())
