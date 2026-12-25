"""Phase 6 check: text valid, no open review finding, story pass current, artwork redrawn. All four at once; exit 1 on any."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = (
    'tools/batches.py check',
    'tools/review.py --open',
    'tools/sk.py qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts --polish docs/polish.md',
    '-m pytest -q tests/test_gfx.py',
)

# stdin: the harness runs this with an invalid stdin handle, which Popen would try to duplicate
runs = [(c, subprocess.Popen([sys.executable, '-X', 'utf8', *c.split()], cwd=ROOT, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')) for c in CHECKS]
bad = 0
for name, run in runs:
    out = run.communicate()[0].strip()
    bad |= run.returncode != 0
    print(f"{'FAIL' if run.returncode else 'ok  '} {name}\n     {out if run.returncode else out.splitlines()[-1]}")
sys.exit(bad)
