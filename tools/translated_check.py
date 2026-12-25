"""Phase 6 check: text valid and complete, no open review finding, story pass current with script/, artwork redrawn.
All at once; exit 1 on any."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ROOT / 'work/qa/story/chapters'
CHECKS = (
    'tools/batches.py lint',
    'tools/review.py --open',
    'tools/sk.py qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts --polish docs/polish.md',
    '-m pytest -q tests/test_gfx.py',
)


def start(*args):
    # stdin: the harness runs this with an invalid stdin handle, which Popen would try to duplicate
    return subprocess.Popen([sys.executable, '-X', 'utf8', *args], cwd=ROOT, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')


def texts(folder):
    return {p.name: p.read_bytes() for p in Path(folder).glob('*.txt')}


bad = 0
with tempfile.TemporaryDirectory() as tmp:
    fresh = start('tools/batches.py', 'chapters', '--out', tmp)
    runs = [(c, start(*c.split())) for c in CHECKS]
    log = fresh.communicate()[0]
    now, reviewed = texts(tmp), texts(CHAPTERS)
    stale = sorted(n for n in now.keys() | reviewed.keys() if now.get(n) != reviewed.get(n))
    bad |= fresh.returncode != 0 or not now or bool(stale)
    print(f"{'FAIL' if bad else 'ok  '} story chapters match script/\n     {(stale or log.strip()) if bad else len(now)}")
for name, run in runs:
    out = run.communicate()[0].strip()
    bad |= run.returncode != 0
    print(f"{'FAIL' if run.returncode else 'ok  '} {name}\n     {out if run.returncode else out.splitlines()[-1]}")
sys.exit(bad)
