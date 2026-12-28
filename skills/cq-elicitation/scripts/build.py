"""Render Markdown and engine inputs from CQ YAML. Use --check for drift."""
import argparse
import json
import re
from pathlib import Path

import yaml

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
parser.add_argument('--check', action='store_true')
parser.add_argument('--review', action='store_true', help='Check decision coverage before rendering')
args = parser.parse_args()
root = args.root
choices = dict(origin='explicit derived hypothesis', mapping='draft mapped',
               syntax='unchecked valid invalid', execution='not_run fixture target failed',
               verification='unverified passed failed')


def emit(path, text):
    if args.check:
        if path.read_text() != text:
            raise SystemExit(f'Stale output: {path}')
    else:
        path.write_text(text)


def render(path):
    q = yaml.safe_load(path.read_text())
    key = path.stem
    if not re.fullmatch(r'CQ-\d+', key) or q['id'] != key:
        raise SystemExit(f'Invalid ID: {path}')
    for field in 'title question role scenario reason answer data model'.split():
        if not isinstance(q.get(field), str) or not q[field].strip():
            raise SystemExit(f'{key}: missing {field}')
    for field in ('sources', 'concepts', 'relations', 'assumptions'):
        items = q.get(field)
        if not isinstance(items, list) or (not items and field != 'assumptions') or not all(
                isinstance(v, str) and v.strip() for v in items):
            raise SystemExit(f'{key}: invalid {field}')
    for field, allowed in choices.items():
        if q[field] not in allowed.split():
            raise SystemExit(f'{key}: invalid {field}')
    if q['execution'] in ('fixture', 'target') and q['syntax'] != 'valid':
        raise SystemExit(f'{key}: inconsistent syntax')
    if q['execution'] == 'target' and q['mapping'] != 'mapped':
        raise SystemExit(f'{key}: unmapped target')
    if q['verification'] != 'unverified' and (
            not q.get('expected') or q['execution'] not in ('fixture', 'target')):
        raise SystemExit(f'{key}: no comparable result')
    file = key + '.rq'
    if not (root / 'queries' / file).read_text().strip():
        raise SystemExit(f'{key}: empty query')
    lines = [f"# {key} {q['title']}", q['question'], f"[SPARQL](../queries/{file})"]
    for k, v in q.items():
        if k not in ('id', 'title', 'question'):
            lines.append(f"**{k}** " + (' · '.join(v) or '—' if isinstance(v, list) else
                                       json.dumps(v, ensure_ascii=False) if isinstance(v, dict) else v))
    emit(path.with_suffix('.md'), '\n\n'.join(lines) + '\n')
    entry = {k: q[k] for k in ('id', 'title', 'question', 'defaults', 'expected') if k in q}
    return dict(entry, file=file, implemented=q['mapping'] == 'mapped')


def review():
    records = {p.stem: yaml.safe_load(p.read_text()) for p in (root / 'cqs').glob('*.yaml')}
    for key, q in records.items():
        def require(ok, field):
            if not ok:
                raise SystemExit(f'{key}: review {field}')
        if q.get('purpose') == 'metric':
            require(records.get(q.get('parent'), {}).get('purpose') == 'decision', 'parent')
            continue
        require(q.get('purpose') == 'decision', 'purpose')
        for field in ('action', 'exception'):
            require(isinstance(q.get(field), str) and q[field].strip(), field)
        require(q.get('support') in ('full', 'partial', 'blocked'), 'support')
        if q['support'] == 'blocked':
            require(q.get('verification') == 'unverified', 'blocked verification')
            continue
        query = (root / 'queries' / (key + '.rq')).read_text()
        projection = re.search(r'(?is)\bSELECT\b(.*?)(?:\bWHERE\b|\{)', query)
        require(projection, 'SELECT')
        # Count only named outputs, excluding variables inside expressions.
        cols = set()
        depth = 0
        previous = ''
        for token in re.findall(r'[()]|\?\w+|\w+', projection[1]):
            if token.startswith('?') and (depth == 0 or (depth == 1 and previous == 'AS')):
                cols.add(token[1:])
            depth += (token == '(') - (token == ')')
            previous = token.upper()
        target, evidence = q.get('target'), q.get('evidence')
        require(target in cols, 'target')
        require(isinstance(evidence, list) and evidence and set(evidence) <= cols - {target}, 'evidence')


if args.review:
    from rules import validate_rules
    decisions = {p.stem for p in (root / "cqs").glob("*.yaml") if yaml.safe_load(p.read_text()).get("purpose") == "decision"}
    review()
    validate_rules(yaml.safe_load((root / "rules.yaml").read_text()), decisions)

entries = [render(p) for p in sorted((root / 'cqs').glob('*.yaml'))]
if not entries:
    raise SystemExit('No CQ files')
for name in ('questions.json', 'queries/manifest.json'):
    emit(root / name, json.dumps(entries, ensure_ascii=False, indent=2) + '\n')
