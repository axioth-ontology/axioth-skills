"""Run with python3 scripts/test_review.py. No network or real data."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import yaml
from rules import validate_rules


def test_review():
    build = Path(__file__).with_name('build.py').resolve()
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for folder in ['cqs', 'queries']:
            (root / folder).mkdir()
        sample = (build.parents[1] / "examples/access.yaml").read_text()
        (root / "rules.yaml").write_text(sample)
        rule = yaml.safe_load(sample)[0]
        for change in [dict(cqs=["CQ-99"]), dict(status="confirmed"), dict(alternatives=["one"]), dict(boundary=dict(rule["boundary"], after="Admit"))]:
            try:
                validate_rules([dict(rule, **change)], {"CQ-01"})
            except SystemExit:
                continue
            raise AssertionError(change)
        base = yaml.safe_load((build.parents[1] / 'assets/templates/CQ.yaml').read_text())
        for field in ('title question role scenario reason answer data model action exception').split():
            base[field] = field
        base.update(sources=['§1'], concepts=['Item'], relations=['source'], target='item',
                    evidence=['proof'], support='partial')

        def check(query, fail='', **kwargs):
            (root / 'cqs/CQ-01.yaml').write_text(yaml.safe_dump(dict(base, **kwargs)))
            (root / 'queries/CQ-01.rq').write_text(query)
            proc = subprocess.run([sys.executable, build, root, '--review'], capture_output=True, text=True)
            assert (proc.returncode != 0 and fail in proc.stderr) if fail else proc.returncode == 0, proc.stderr

        detail = 'SELECT ?item ?proof WHERE { ?item <urn:source> ?proof }'
        count = 'SELECT (COUNT(DISTINCT ?item) AS ?n) WHERE { ?item <urn:source> ?proof }'
        check(detail)
        check(count, 'target')
        check(detail, 'evidence', evidence=['item'])
        check(detail, 'action', action='')
        check(detail, 'exception', exception='')
        check(count, 'parent', purpose='metric')
        check(count, support='blocked')
        check(count, 'blocked verification', support='blocked', verification='passed')


if __name__ == '__main__':
    test_review()
