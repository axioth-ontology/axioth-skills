"""Structural checks. A human still evaluates the policy and its provenance."""


def validate_rules(rules, decisions):
    if not isinstance(rules, list) or not rules:
        raise SystemExit('Expected nonempty rules.yaml')
    seen, questions, covered = set(), set(), set()
    for rule in rules:
        key = rule.get('id')

        def require(value, field):
            if not value:
                raise SystemExit(f'{key}: invalid rule {field}')

        def strings(items):
            return isinstance(items, list) and items and all(isinstance(x, str) and x.strip() for x in items)

        require(strings([key]) and key not in seen, 'id')
        seen.add(key)
        require(rule.get('origin') in ('explicit', 'derived', 'hypothesis'), 'origin')
        require(rule.get('status') in ('open', 'confirmed'), 'status')
        require(rule.get('priority') in ('P0', 'P1', 'P2'), 'priority')
        require(strings(rule.get('sources')), 'sources')
        require(strings(rule.get('cqs')) and set(rule['cqs']) <= decisions, 'cqs')
        covered.update(rule['cqs'])
        for field in 'decision condition consequence time precedence exception authority impact'.split():
            require(strings([rule.get(field)]), field)
        b = rule.get('boundary')
        require(isinstance(b, dict) and strings([b.get(x) for x in ('fixed','changed','before','after')])
                and b['before'].strip() != b['after'].strip(), 'boundary')
        if rule['status'] == 'open':
            options = rule.get('alternatives')
            require(strings(options) and len(set(x.strip() for x in options)) >= 2, 'alternatives')
            q = rule.get('expert_question')
            require(strings([q]) and q.strip() not in questions, 'expert_question')
            questions.add(q.strip())
        else:
            require(rule['origin'] != 'hypothesis' and strings([rule.get('approval')]), 'approval')
    if decisions - covered:
        raise SystemExit(f'Unlinked decisions: {sorted(decisions - covered)}')
