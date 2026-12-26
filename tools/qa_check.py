"""qa_check.py: phase 8's one command. Exit 0 only when, for the disc now in build/:

  smoke      it boots from cold to the title and shows a picture
  verdicts   every sheet of tools/debug/sweep.py and tour.py has a current "ok"/"fixed" verdict on this very build, and
             docs/polish.md is ticked (qa_gate.py)
  coverage   every string was drawn in some run, or is waived with a reason in docs/text_unshown.tsv (textcover.py)
  centring   the text of every message box and of the yes/no boxes sits in the middle (inkbox.py)

The sheets, logs and verdicts live in work/ (not in git): docs/re/debug.md says how to make them.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from skill import SCRIPTS  # noqa: E402

RUNS = ROOT / 'work/qa/runs/en'
# shots are 597 x 448, the box is centred on x = 299: (x, width) of its inside, normal and wide
INSIDE = (142, 315), (80, 439)
WHITE = 225, 225, 225
# " leveled up" and "Obtained ": halves the game joins to a name (whole in question_4 and question_5), centred with the space
HALVES = 'messages_0/msg_018.png', 'messages_3/msg_017.png'
# run, shot, then y and height of each line, or x, y, w, h where only a part of the line is the text (a selected choice)
BOXES = [
    *[(f'question_{n}', 'f000104', (184, 24), (242, 24)) for n in range(1, 4)],
    ('question_0', 'f000104', (184, 24), (262, 213, 75, 24), (242, 24)),
    ('hero', 'f000386', (184, 24), (262, 213, 75, 24), (242, 24)),
    ('save', 'f000260', (184, 24), (262, 213, 75, 24), (242, 24)),
    ('slots', 'f000626',(184, 24), (242, 24)),
]


def skill(script, *args):
    run = subprocess.run([sys.executable, '-X', 'utf8', str(Path(SCRIPTS) / script), *map(str, args)], cwd=ROOT,
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
    return run.returncode, run.stdout.strip()


def coverage():
    strings = ROOT / 'build/strings_all.tsv'
    strings.write_text(''.join((ROOT / f'build/{n}.tsv').read_text('utf-8') for n in ('strings', 'strings_ui')), 'utf-8')
    return skill('textcover.py', 'work/qa/cover', strings, '--waive', 'docs/text_unshown.tsv')


def off_centre(left_right, tol=3):
    return left_right is None or abs(left_right[0] - left_right[1]) > tol


def centring():
    sys.path.append(str(SCRIPTS))
    from inkbox import margins
    from sheet import read_png
    messages = sorted(RUNS.glob('messages_*/msg_*.png'))
    bad = [] if messages else ['no message box shots']
    for shot in messages:
        _, _, bpp, rows = read_png(str(shot))
        for x, w in INSIDE:
            m = margins(rows, bpp, (x, 180, w, 88), 60, ink=WHITE)
            if m and min(m[:2]) > 2:  # else the text (or the screen beside a narrow box) reaches the edge: try the wide one
                break
        if off_centre(m, 8 if f'{shot.parent.name}/{shot.name}' in HALVES else 3):
            bad.append(f'{shot.parent.name}/{shot.name} {m}')
    for run, name, *lines in BOXES:
        shot = RUNS / run / f'{name}.png'
        if not shot.is_file():
            bad.append(f'{run}/{name}: no shot')
            continue
        _, _, bpp, rows = read_png(str(shot))
        for line in lines:
            rect = line if len(line) == 4 else (INSIDE[0][0], line[0], INSIDE[0][1], line[1])
            m = margins(rows, bpp, rect, 60, ink=WHITE)
            if off_centre(m):
                bad.append(f'{run}/{name} {rect} {m}')
    return int(bool(bad)), '\n'.join(bad) or f'{len(messages)} message boxes and {len(BOXES)} choice boxes centred'


def main():
    jobs = {
        'smoke': lambda: skill('emu.py', 'build/black_matrix_ii_en.cue', '--out', 'work/qa/smoke', '--route',
                               'tools/routes/boot.txt', '--smoke', '--timeout', '1500'),  # slow beside other emulators
        'verdicts': lambda: skill('qa_gate.py', 'check', 'work/qa/manifest.tsv', 'work/qa/verdicts', '--polish', 'docs/polish.md'),
        'coverage': coverage,
        'centring': centring,
    }
    with ThreadPoolExecutor() as pool:
        results = list(pool.map(lambda job: job(), jobs.values()))
    for name, (code, text) in zip(jobs, results):
        print(name, 'FAIL\n' + text[-3000:] if code else 'ok: ' + text.splitlines()[-1])
    return int(any(code for code, _ in results))


if __name__ == '__main__':
    sys.exit(main())
