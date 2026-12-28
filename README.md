# Axioth Skills

Turn research objectives into testable competency questions for ontology design and evaluation. [cq-elicitation](skills/cq-elicitation/SKILL.md) helps an agent extract candidate rules, surface policy disagreements, write SPARQL and test answers against RDF.

A reviewer needs to know whether to request missing submissions before closing a statement. A zero submission and a missing submission can produce the same total. The skill asks which records are missing and returns the affected keys and supporting evidence. [Follow the example from brief to tested query](#how-cq-elicitation-generates-questions).

## Install and invoke

Run this command from the root of the project where you want to use the skill.

~~~sh
npx skills add axioth-ontology/axioth-skills
~~~

The installer fetches the skill from GitHub. You need Git, network access and Node.js with npm and npx. We tested Skills CLI 1.12.2 with Node.js 24.14.1 and npx 11.11.0. That CLI version requires Node.js 22.20.0 or later.

The default command can detect the current agent. In our Codex session it installed the skill in `.agents/skills/cq-elicitation/` without prompting for an agent. To choose a specific client, run **one** of the following commands instead.

~~~sh
# Claude Code
npx skills add axioth-ontology/axioth-skills --skill cq-elicitation -a claude-code

# Codex
npx skills add axioth-ontology/axioth-skills --skill cq-elicitation -a codex
~~~

These commands use project scope. Keep that scope if prompted. Check for an existing installation before replacing files. In fresh projects the installer created `skills-lock.json` at the project root and copied the skill to the paths below.

### Try the installed skill

Start a new session in the same project with your chosen client signed in. The example files come with the skill. You can run this exercise without a separate checkout of this repository.

#### Start with examples

In Claude Code, type `/cq-` and press Tab on `/cq-elicitation`. The completed command shows the hint `[request or 1-5] (empty for examples)` in Claude Code 2.1.357. Press Enter without a request to see five starting points.

1. **Current project** — Read this project's README and propose CQs for its main decisions.
2. **New domain** — Explore library lending and identify the questions a librarian needs answered.
3. **Business documents** — Read a settlement brief and derive CQs with source references.
4. **Rules and exceptions** — Find renewal rules and test what changes on the expiry date.
5. **Existing ontology** — Check which CQs an OWL model and its RDF data can answer.

The skill waits for your reply before inspecting the project or creating files. Reply with a number, add details such as `3 Use ./brief.md`, or describe your own task. If an essential input is missing, the skill asks for it. In Codex CLI 0.178.0, typing `$cq-` shows the skill name and description. Select **CQ Elicitation** and submit `$cq-elicitation` for the same menu. Codex does not display the Claude Code argument hint in this version.

The menu follows your explicit language request, then the recent conversation, then the client's response language setting. A Korean conversation or Korean setting gives Korean examples. With no language cue, the menu defaults to English. The autocomplete hint itself is fixed in English.

#### Start with a request

Include a request with the command to skip the menu. If the client selects the skill from a natural-language request, it also proceeds directly.

**Claude Code** · `.claude/skills/cq-elicitation/SKILL.md`

~~~text
/cq-elicitation Read the installed skill's examples/music/brief.md and examples/music/data.ttl. Write one CQ about missing daily or monthly amounts, predict the missing keys and return a SPARQL SELECT query. Treat submitted zeros as present.
~~~

**Codex** · `.agents/skills/cq-elicitation/SKILL.md`

~~~text
$cq-elicitation Read the installed skill's examples/music/brief.md and examples/music/data.ttl. Write one CQ about missing daily or monthly amounts, predict the missing keys and return a SPARQL SELECT query. Treat submitted zeros as present.
~~~

With Claude Code 2.1.357 and Codex CLI 0.178.0, both generated queries returned `C02` (daily amount) and `D` (monthly amount) when run separately against the bundled RDF in Oxigraph. Track E has submitted zeros and stays out of the results. The [worked example](#how-cq-elicitation-generates-questions) explains why this distinction matters.

Keep private inputs and generated work outside public repositories.

### Manual installation

If you prefer to skip npx, run these commands in a Unix shell at your project root. Copy the entire skill folder using the pair of commands for your client, then start a new session as above.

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

The agent can draft questions and queries without Python. The structured build and review checks require Python 3.10+ and PyYAML 6. To reproduce the example without an agent, start at your project root and choose the skill directory you installed.

~~~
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

Both checks exit silently on success. Omit `--check` to regenerate CQ Markdown, questions.json and queries/manifest.json from cqs/*.yaml and queries/*.rq. For new work, copy [the templates](skills/cq-elicitation/assets/templates) into a separate directory, placing each question and same-ID query in those two subdirectories.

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

**Separate policy from computation.** Brief §3 mentions a fee. For rule R-01, the expert question is “Does the KRW 100 statement for A already reflect the KRW 10 fee?” The [CQ-03 query](skills/cq-elicitation/examples/music/queries/CQ-03.rq) calculates 100 − 10 = 90. If the fee was already deducted, the amount stays at 100. The graph has no field for prior deductions, so the payments officer must confirm the interpretation.

**Check which period the question covers.** Rule R-02 asks whether January means the month of usage or payment. A earned KRW 40 on January 1 and KRW 60 on January 2. The second payment moves to February. Grouping by usage gives January a total of 100. Grouping by payment gives 40 if only that payment moves. The fixture represents one usage month and lacks a payment date. The second result is a counterfactual from brief §4. Testing it would require payment dates and an expected schedule built on the same basis.

**Turn an apparent match into a testable exception.** Track C has a daily total of 80 and a statement of 80. Brief §2 also requires every scheduled day to have a submission. The [CQ-01 query](skills/cq-elicitation/examples/music/queries/CQ-01.rq) starts from `m:due`, reads `m:amount` optionally and compares the number of scheduled days with the number of amounts received. It returns the statement, observed total, monthly amount and status. The [CQ-02 query](skills/cq-elicitation/examples/music/queries/CQ-02.rq) then identifies the missing records.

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
