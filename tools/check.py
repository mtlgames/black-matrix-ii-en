"""check.py: the repo's one-command check (the pre-commit hook runs it). Every test file in its own pytest, all at once."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    # stdin: the harness runs this with an invalid stdin handle, which Popen would try to duplicate
    runs = [(f.name, subprocess.Popen([sys.executable, '-X', 'utf8', '-m', 'pytest', '-q', str(f)], cwd=ROOT,
                                      stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, encoding='utf-8'))
            for f in sorted((ROOT / 'tests').glob('test_*.py'))]
    bad = 0 if runs else 1
    for name, run in runs:
        out = run.communicate()[0]
        bad |= run.returncode != 0
        print(name, out if run.returncode else out.strip().splitlines()[-1])
    return int(bad)


if __name__ == '__main__':
    sys.exit(main())
