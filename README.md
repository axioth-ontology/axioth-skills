# Axioth Skills

Turn research objectives into testable competency questions for ontology design and evaluation. [cq-elicitation](skills/cq-elicitation/SKILL.md) helps you trace questions to sources, identify competing rules and test SPARQL answers against RDF.

[Install](#install-and-invoke) · [Try it](#try-the-installed-skill) · [Update](#update-skills) · [How it works](#how-cq-elicitation-generates-questions) · [Run checks](#quick-start)

## Install and invoke

From your project root, run the following command with Git, network access and Node.js with npm and npx.

~~~sh
npx skills add axioth-ontology/axioth-skills
~~~

In the installer, **Universal** includes **Codex** (`.agents/skills`). For Claude Code, select **Claude Code**. To select a client explicitly, use one of these project installs instead.

~~~sh
# Claude Code
npx skills add axioth-ontology/axioth-skills --skill cq-elicitation -a claude-code -p

# Codex
npx skills add axioth-ontology/axioth-skills --skill cq-elicitation -a codex -p
~~~

Project installs record the source in `skills-lock.json`. Use `-g` instead of `-p` for a user-wide install. We tested [Skills CLI](https://github.com/vercel-labs/skills) 1.12.2 with Node.js 24.14.1 and npx 11.11.0. This CLI version requires Node.js 22.20.0 or later.

### Try the installed skill

Start a new session in the same project. Choose the command for your client.

| Client | Show examples | Start a task immediately |
| --- | --- | --- |
| Claude Code | `/cq-elicitation` | `/cq-elicitation Derive CQs from ./brief.md and cite each source.` |
| Codex | `$cq-elicitation` | `$cq-elicitation Derive CQs from ./brief.md and cite each source.` |

#### Start with examples

Submit the command alone. The skill waits for a number or free text before inspecting files or creating output. Try `3 Use ./brief.md` or choose a starting point.

1. **Current project** — Identify decisions in the project README.
2. **New domain** — Explore questions a librarian needs answered about lending.
3. **Business documents** — Derive CQs from a settlement brief with source references.
4. **Rules and exceptions** — Test what changes on a renewal deadline.
5. **Existing ontology** — Check which CQs an OWL model and RDF data can answer.

The menu uses your language request, recent conversation or client language setting, in that order. It defaults to English. Claude Code 2.1.357 shows an English argument hint after typing `/cq-` and completing with Tab. Codex CLI 0.178.0 shows the skill name and description for `$cq-`.

#### Start with a request

Append a request to either command to skip the menu. Natural-language requests also skip it when the client selects the skill. Try this request with the bundled example, which needs no separate checkout.

> Read the installed skill's examples/music/brief.md and examples/music/data.ttl. Write one CQ about missing daily or monthly amounts, predict the missing keys and return a SPARQL SELECT query. Treat submitted zeros as present.

Queries from both clients returned `C02` (daily) and `D` (monthly) in Oxigraph. Track E submitted zeros and stays out of the results. [See how the example works](#how-cq-elicitation-generates-questions).

Keep private inputs and generated work outside public repositories.

## Update skills

For a CLI installation, run `npx skills check` to see available updates and local changes without installing anything. From the project root, choose the scope that matches your installation.

| Action | Current project (`-p`) | User-wide install (`-g`) |
| --- | --- | --- |
| Check only | `npx skills check -p` | `npx skills check -g` |
| Update only this skill | `npx skills update cq-elicitation -p` | `npx skills update cq-elicitation -g` |
| Update every tracked skill in scope | `npx skills update -p` | `npx skills update -g` |

Save any local edits before updating. For a [manual installation](#manual-installation), run `git -C axioth-skills pull --ff-only`, move the old skill folder outside the client's skills directory and repeat the copy step below. Start a fresh session after updating.

### Manual installation

To install without npx, clone the repository at your project root. In a Unix shell, use the two commands for your client. Check for an existing copy first. Copy the entire `cq-elicitation` directory so that `SKILL.md` stays together with its references, scripts, templates and examples.

~~~sh
git clone --depth 1 https://github.com/axioth-ontology/axioth-skills.git

# Claude Code
mkdir -p .claude/skills
cp -R axioth-skills/skills/cq-elicitation .claude/skills/

# Codex
mkdir -p .agents/skills
cp -R axioth-skills/skills/cq-elicitation .agents/skills/
~~~

## Quick start

Drafting CQs and SPARQL requires no Python. To check the bundled example without an agent, use Python 3.10+ and PyYAML 6. Start at your project root.

~~~sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'PyYAML>=6,<7'
# Choose one directory
cd .claude/skills/cq-elicitation  # Claude Code
# cd .agents/skills/cq-elicitation  # Codex
# cd skills/cq-elicitation  # Inside an Axioth Skills source checkout
python scripts/build.py examples/music --review --check
python scripts/test_review.py
~~~

Both checks exit silently on success. Omit `--check` to regenerate CQ Markdown, `questions.json` and `queries/manifest.json`. For new work, copy [the templates](skills/cq-elicitation/assets/templates) into a separate directory. Pair each `cqs/CQ-01.yaml` with a matching `queries/CQ-01.rq`.

## RDF tests

Use Node.js 24 and pnpm 10.33.0 for the optional integration test. From the skill directory, install the tested public engine revision in a temporary directory.

~~~sh
engine=$(mktemp -d)
git clone https://github.com/axioth-ontology/axioth-engine.git "$engine"
git -C "$engine" checkout 5e314dc2f8ed92fc1033ea8ea7b6b28f35bb911f
(cd "$engine" && pnpm install --frozen-lockfile)
node scripts/test.mjs "$engine"
~~~

The test loads synthetic Turtle into an in-memory Oxigraph store, compares answers and changes the fixture to confirm that stale expectations fail. Expect `Fixture and negative controls passed`. An existing engine checkout with dependencies installed also works.

## How cq-elicitation generates questions

The [cq-elicitation skill](skills/cq-elicitation/SKILL.md) starts with a decision someone needs to make. The first three layers establish what the ontology should answer before the researcher checks which facts the current schema can express. This preserves unanswered questions as research findings.

| Layer | Input and reasoning | What passes to the next layer | Why separate it |
| --- | --- | --- | --- |
| 1. Scope | Read the brief. Identify who acts, what triggers the decision and which records, dates and units matter. | [Scope](skills/cq-elicitation/examples/music/scope.yaml) with a follow-up action for each role | Two people can use the same data to make different decisions. |
| 2. Rules and evidence | Trace each condition to a source. Vary one input at a time, then compare competing rules on identical inputs. | [Rule register](skills/cq-elicitation/examples/music/rules.yaml) with sources, alternatives, impacts and questions for experts | A plausible interpretation can reverse a decision. |
| 3. Candidate questions | Work backward from each action to the evidence it requires. Merge equivalent questions and keep distinctions exposed by counterexamples. | [CQ records](skills/cq-elicitation/examples/music/cqs) with IDs, origins, targets, evidence and exceptions | A count can hide which records require action. |
| 4. Model and data coverage | Compare each CQ with the [ontology](skills/cq-elicitation/examples/music/ontology.ttl) and [RDF snapshot](skills/cq-elicitation/examples/music/data.ttl). Identify available paths and missing inputs. | A support level, a matching [SPARQL file](skills/cq-elicitation/examples/music/queries) and a [gap analysis](skills/cq-elicitation/examples/music/gap-analysis.md) | A missing value and a missing relation require different remedies. |
| 5. Verification and review | Predict rows independently, execute the queries when possible and change a boundary condition. | Test results and [open choices for experts](skills/cq-elicitation/examples/music/expert-review.md) that feed back into the rules and CQs | A passing query can still rely on an unsettled policy. |

### Worked example: which January statements need review?

The [synthetic brief](skills/cq-elicitation/examples/music/brief.md) covers five tracks on January 1 and 2, 2026. The analyst investigates discrepancies, the reviewer requests missing records and the payments officer checks fees. Each role needs a different answer.

| Origin | Question from the example | What the answer changes |
| --- | --- | --- |
| [CQ-01 · Explicit](skills/cq-elicitation/examples/music/cqs/CQ-01.yaml) | For each track, does the sum of daily gross amounts match the monthly statement? | The analyst investigates a mismatch only after checking completeness. |
| [CQ-02 · Derived](skills/cq-elicitation/examples/music/cqs/CQ-02.yaml) | Which daily or monthly records should the reviewer request? | The reviewer needs specific keys to request a correction. |
| [CQ-03 · Hypothesis](skills/cq-elicitation/examples/music/cqs/CQ-03.yaml) | For tracks with a stated fee, what would remain after deducting it from the monthly amount? | The payments officer can quantify the risk of a second deduction. |

**Separate policy from computation (R-01, brief §3).** The payments officer asks “Does the KRW 100 statement for A already reflect the KRW 10 fee?” The [CQ-03 query](skills/cq-elicitation/examples/music/queries/CQ-03.rq) calculates 100 − 10 = 90. If the fee was already deducted, the amount stays at 100. The graph has no field for prior deductions.

**Check the reporting period (R-02, brief §4).** A earned KRW 40 and 60 on January 1 and 2. Paying the second amount in February leaves January at 100 by usage or 40 by payment. The fixture covers one usage month. Testing the payment alternative requires payment dates and a corresponding submission schedule.

**Test an apparent match (brief §2).** Track C’s totals agree, but the reviewer also needs a submission for every scheduled day.

The [CQ-01 query](skills/cq-elicitation/examples/music/queries/CQ-01.rq) starts from `m:due`, reads `m:amount` optionally and compares the number of scheduled days with the number of amounts received. It returns the statement, observed total, monthly amount and status. The [CQ-02 query](skills/cq-elicitation/examples/music/queries/CQ-02.rq) then identifies the missing records.

| Evidence for C | CQ-01 result | CQ-02 action for C |
| --- | --- | --- |
| C01 has 80, C02 has no amount | 80 against 80, `missing` | Request C02 |
| Add only `m:C02 m:amount 0 .` for C | 80 against 80, `match` | No request |

If C02 itself were absent from the schedule, these queries could miss the omission. A researcher would need an independent calendar to test schedule completeness. Keep the broader question in the gap analysis and qualify the answer as applying to the supplied schedule.

### What the agent and the scripts verify

- **The agent** interprets sources, proposes rules, constructs counterexamples and writes the CQ and query files. A domain expert resolves policy choices. The [review guide](skills/cq-elicitation/references/review.md) describes how to prioritize them.
- **The Python tools** check required fields, rule links and simple SELECT outputs with [build.py](skills/cq-elicitation/scripts/build.py) and [rules.py](skills/cq-elicitation/scripts/rules.py) in review mode. The build renders Markdown and JSON. Adding `--check` compares existing files with the expected rendering. These checks cannot establish that a rule follows from its source.
- **The [RDF test](skills/cq-elicitation/scripts/test.mjs)** runs the three bundled queries in memory, checks expected answers and changes the data to make stale expectations fail. The example records `support: partial`, `mapping: draft`, `execution: fixture` and `verification: passed`. The [engine](skills/cq-elicitation/references/engine.md) still reports `todo` because the mapping uses provisional IRIs. Confirm target IRIs and paths and verify the answers on an authorized snapshot before claiming target coverage.

## Contribute

Use synthetic inputs only. Add a minimal boundary case, expected answers and a negative control. Run the Python checks and the RDF test above. Open a pull request explaining the decision, evidence and remaining uncertainty. Exclude local settings, credentials and private records.

[MIT License](LICENSE)
