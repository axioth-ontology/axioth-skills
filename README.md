# Axioth Skills

Turn research objectives into testable competency questions for ontology design and evaluation. [cq-elicitation](skills/cq-elicitation/SKILL.md) helps an agent extract candidate rules, surface policy disagreements, write SPARQL and test answers against RDF.

A reviewer needs to know whether to request missing submissions before closing a statement. A zero submission and a missing submission can produce the same total. The skill asks which records are missing and returns the affected keys and supporting evidence.

## Install and invoke

In a fresh directory, clone this repository and copy the complete skill folder. Choose the command for your agent. For an existing project, use its project directory as the destination and check for a previous installation first.

~~~
git clone https://github.com/axioth-ontology/axioth-skills.git
cd axioth-skills
# Codex
mkdir -p .agents/skills
cp -R skills/cq-elicitation .agents/skills/
# Claude Code
mkdir -p .claude/skills
cp -R skills/cq-elicitation .claude/skills/
~~~

Start a new session in that project. For Codex, try this prompt.

~~~
$cq-elicitation Read skills/cq-elicitation/examples/music/brief.md.
Identify decisions and competing rules before inspecting the RDF.
Write English questions, expert review and local SPARQL to a new output directory.
~~~

For Claude Code, use `/cq-elicitation` followed by the same request. The instructions and worked example include Korean. Ask for output in your preferred language. Keep private inputs and generated work outside public repositories.

## Quick start

Use Python 3.10+ and PyYAML 6. The agent authors the YAML and queries. The Python tool renders and checks them. From the repository root, reproduce the synthetic example without an agent.

~~~
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'PyYAML>=6,<7'
cd skills/cq-elicitation
python scripts/build.py examples/music --review --check
python scripts/test_review.py
~~~

Both checks exit silently on success. Omit `--check` to regenerate CQ Markdown, questions.json and queries/manifest.json from cqs/*.yaml and queries/*.rq. For new work, copy [the templates](skills/cq-elicitation/assets/templates) into a separate directory, placing each question and same-ID query in those two subdirectories.

| Input | Expected output |
| --- | --- |
| A submitted 100 and has a statement of 100 | A matches under the provisional usage-month rule |
| C submitted 80, has a statement of 80 and one missing submission | C is incomplete and C02 needs review |
| E submitted zero and has a zero statement | E matches |

Inspect the [brief](skills/cq-elicitation/examples/music/brief.md), [rules](skills/cq-elicitation/examples/music/rules.yaml), [first question](skills/cq-elicitation/examples/music/cqs/CQ-01.md), [query](skills/cq-elicitation/examples/music/queries/CQ-01.rq) and [expert review](skills/cq-elicitation/examples/music/expert-review.md).

## RDF tests

Use Node.js 24 and pnpm 10.33.0 for the optional integration test. From the skill directory, install the tested public engine revision in a temporary directory.

~~~
engine=$(mktemp -d)
git clone https://github.com/axioth-ontology/axioth-engine.git "$engine"
git -C "$engine" checkout 5e314dc2f8ed92fc1033ea8ea7b6b28f35bb911f
(cd "$engine" && pnpm install --frozen-lockfile)
node scripts/test.mjs "$engine"
~~~

The test loads synthetic Turtle into an in-memory Oxigraph store, compares answers and changes the fixture to confirm that stale expectations fail. Expect `Fixture and negative controls passed`. An existing engine checkout with dependencies installed also works.

## Review a decision

1. Record the actor, trigger, action and source location. Label each rule and question explicit, derived or hypothetical. Change one condition at a time and compare outcomes under competing interpretations.
2. Ask the accountable expert which policy applies. Link each open rule to affected questions and rank by impact. An ontology question asks for observable evidence. A policy choice stays open until confirmed.
3. Record full, partial or blocked support separately from execution. Return the target and evidence together. Link aggregate metrics to their decision. Missing evidence alone cannot establish a prohibition.
4. Use local read-only SELECT or ASK queries with explicit prefixes. Strict decision review expects named SELECT outputs. Document blocked decisions in gap-analysis.md and keep proposed mappings in draft.

Structural checks verify fields, links and simple projections. They cannot prove semantic correctness, detect every duplicate or establish policy approval. Fixture success leaves the example in draft. Validate mappings on an authorized snapshot and independently check expected rows before relying on a result.

## Contribute

Use synthetic inputs only. Add a minimal boundary case, expected answers and a negative control. Run the Python checks and the RDF test above. Open a pull request explaining the decision, evidence and remaining uncertainty. Exclude local settings, credentials and private records.

[MIT License](LICENSE)
