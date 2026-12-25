"""check.py: the repo's one-command check (the pre-commit hook runs it). Every test file in its own pytest, the text
lint (control codes too) and the width gate, all at once."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    # stdin: the harness runs this with an invalid stdin handle, which Popen would try to duplicate
    jobs = [(f.name, ['-m', 'pytest', '-q', str(f)]) for f in sorted((ROOT / 'tests').glob('test_*.py'))]
    jobs += [('batches.py lint', ['tools/batches.py', 'lint']), ('lint_text.py', ['tools/lint_text.py'])]
    runs = [(name, subprocess.Popen([sys.executable, '-X', 'utf8', *args], cwd=ROOT, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8'))
            for name, args in jobs]
    bad = 0
    for name, run in runs:
        out = run.communicate()[0]
        bad |= run.returncode != 0
        print(name, out if run.returncode else out.strip().splitlines()[-1])
    return int(bad)


if __name__ == '__main__':
    sys.exit(main())
