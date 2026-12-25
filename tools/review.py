"""Independent reviews through the review agent of docs/decisions.md, a few at a time.

    python -X utf8 tools/review.py bNNN ...             batch reviews: work/review/bNNN.txt (pairs) -> bNNN.md (report)
    python -X utf8 tools/review.py --story NAME ...     story pass: work/qa/story/chapters/NAME.txt -> work/review/story/NAME.md
    --force: again even if the report is there.  --jobs N (default 4)
    python -X utf8 tools/review.py [--story] NAME ... --list              findings with old -> new English, to judge
    python -X utf8 tools/review.py [--story] NAME ... --fixes FILE [--drop id ...]   those suggestions as a
                                                        `batches.py fix` file, without the rejected ones
    python -X utf8 tools/review.py --open      exit 1 while a batch has no report, or a Critical/Important finding has
                                               neither a changed line nor a ruling (docs/review-rulings.tsv: id, reason)

A report without an Assessment counts as failed (exit 1). The controller reads reports, fixes and writes verdicts.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / 'tools'))

from skill import SKILL  # noqa: E402

AGENT = 'antigravity:gemini-4-neon-high'
OUT = ROOT / 'work/review'


def text(path):
    return (ROOT / path).read_text(encoding='utf-8')


def notes(scenes):
    """The scene notes file that mentions these scenes most."""
    files = {p: p.read_text(encoding='utf-8') for p in (ROOT / 'docs/story').glob('*.md')}
    hits = {p: sum(len(re.findall(rf'\b{s}\b', t)) for s in scenes) for p, t in files.items()}
    best = max(hits, key=hits.get)
    return files[best] if hits[best] else ''


def batch_prompt(b):
    pairs = OUT / f'{b}.txt'
    subprocess.run([sys.executable, '-X', 'utf8', 'tools/batches.py', 'pairs', b, '--out', str(pairs)], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    who = {}
    for line in text(f'work/tl/{b}.tsv').splitlines():
        row = line.split('\t')
        who[row[0]] = row[1]
    body = re.sub(r'^>> (\S+) \| ', lambda m: f'>> {m[1]} | {who.get(m[1], "")} | ', pairs.read_text(encoding='utf-8'), flags=re.M)
    scenes = {k[1:5] for k in who if re.match(r's\d{4}:', k)}
    return [('reviewer brief', text('docs/reviewer-brief.md')), ('glossary', text('glossary.md')),
            ('style reference', text('docs/style-reference.md')), ('scene notes', notes(scenes)),
            ('pairs (>> id | speaker label | JP)', body)]


def story_prompt(name):
    return [('story reviewer brief', text('docs/story-reviewer-brief.md')), ('glossary', text('glossary.md')),
            ('style reference', text('docs/style-reference.md')), ('synopsis', text('docs/synopsis.md')),
            ('chapter', text(f'work/qa/story/chapters/{name}.txt'))]


def run(name, story, force):
    out = OUT / ('story' if story else '') / f'{name}.md'
    if out.is_file() and 'Assessment' in out.read_text(encoding='utf-8') and not force:
        return name, 'kept'
    out.parent.mkdir(parents=True, exist_ok=True)
    parts = story_prompt(name) if story else batch_prompt(name)
    prompt = '\n\n'.join(f'<<< {title} >>>\n{body}' for title, body in parts)
    r = subprocess.run([sys.executable, '-X', 'utf8', str(Path(SKILL) / 'scripts/review_agent.py'), AGENT, '--out', str(out)],
                       input=prompt, cwd=ROOT, encoding='utf-8', capture_output=True)
    if r.returncode or 'Assessment' not in out.read_text(encoding='utf-8'):
        return name, 'FAILED ' + (r.stderr or r.stdout)[-300:]
    return name, 'ok'


FINDING = re.compile(r'^- `?([\w/.]+:[0-9a-f]+)`?\s+-\s+(.*?)\s+-\s+(?:\*\*)?EN:(?:\*\*)?\s*(.+)$')


def findings(report):
    """[(severity letter, id, why, English)], and the finding lines without a usable suggestion"""
    level, good, odd = '', [], []
    for line in report.split('### Assessment')[0].splitlines():
        if line.startswith('#### '):
            level = line[5]
        elif line.startswith('- '):
            m = FINDING.match(line)
            if m:
                good.append((level, m[1], m[2], m[3].strip().strip('`')))
            else:
                odd.append(f'{level} {line}')
    return good, odd


def english():
    out = {}
    for f in (ROOT / 'script').rglob('*.json'):
        out |= {s['id']: s['en'].replace('\n', '\\n') for s in json.loads(f.read_text(encoding='utf-8')).get('strings', ())}
    return out


def collect(names, story, fixes, drop):
    old, rows = english(), {}
    for name in names:
        good, odd = findings((OUT / ('story' if story else '') / f'{name}.md').read_text(encoding='utf-8'))
        if not fixes:
            print(f'== {name}')
            for level, key, why, en in good:
                print(f'{level} {key} {why[:150 if level == "M" else 400]}\n    {old.get(key, "?")}\n -> {en}')
            print(*(f'?? {x}' for x in odd), sep='\n')
        rows |= {key: en for _, key, _, en in good if key not in drop}
    if fixes:
        Path(fixes).write_text(''.join(f'{k}\t{v}\n' for k, v in rows.items()), encoding='utf-8', newline='\n')
        print(f'{len(rows)} rows in {fixes}')


def unresolved():
    """Batches without a report, and Critical/Important findings whose English is as it was, with no ruling."""
    now = english()
    ruled = {line.split('\t')[0] for line in text('docs/review-rulings.tsv').splitlines()[1:]}
    bad = []
    for b in sorted(p.stem for p in (ROOT / 'work/tl').glob('b???.tsv')):
        report, pairs = OUT / f'{b}.md', OUT / f'{b}.txt'
        if not report.is_file() or 'Assessment' not in report.read_text(encoding='utf-8'):
            bad.append(f'{b}: no review')
            continue
        then = dict(re.findall(r'^>> (\S+) \| .*\n   (.*)$', pairs.read_text(encoding='utf-8'), re.M))
        good, odd = findings(report.read_text(encoding='utf-8'))
        bad += [f'{b}: {key} {why[:100]}' for level, key, why, _ in good
                if level in 'CI' and key not in ruled and now.get(key) == then.get(key)]
        for line in odd:
            key = re.search(r'[\w/.]+:[0-9a-f]+', line)
            if line[0] in 'CI' and 'none' not in line.lower()[:12] and not (key and key[0] in ruled):
                bad.append(f'{b}: {line[:100]}')
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--open', action='store_true')
    ap.add_argument('--story', action='store_true')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--fixes')
    ap.add_argument('--drop', nargs='*', default=[])
    a = ap.parse_args()
    if a.open:
        bad = unresolved()
        print(*bad, f'{len(bad)} open', sep='\n')
        sys.exit(bool(bad))
    if a.list or a.fixes:
        return collect(a.names, a.story, a.fixes, a.drop)
    bad = 0
    with ThreadPoolExecutor(a.jobs) as pool:
        for name, state in pool.map(lambda n: run(n, a.story, a.force), a.names):
            print(name, state, flush=True)
            bad += state.startswith('FAILED')
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
