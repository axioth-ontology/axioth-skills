# Axioth files and verification

This guide follows axioth-engine revision `5e314dc`, specifically `packages/axioth/src/cq/load.mjs` and `packages/core/src/cq/{analyze,verdict,run}.mjs`. Install the entire directory containing `SKILL.md` for Codex or Claude Code. Run the commands below from that directory.

## Organize the project

Place `scope.yaml`, `rules.yaml`, `gap-analysis.md` and `expert-review.md` at the output root. Match files by ID, such as `cqs/CQ-01.yaml` and `queries/CQ-01.rq`. Adapt the [query template](../assets/templates/CQ.rq) to the question. Declare every prefix in each query. Use local SELECT or ASK queries and exclude remote SERVICE calls and updates. Strict review requires named SELECT outputs for decisions unless blocked.

Use arrays of strings for `sources`, `assumptions`, `concepts` and `relations`. In `data`, distinguish observed, missing and unverified inputs. In `model`, describe supported paths and missing relations. For real mappings, record the IRIs, model version and data snapshot. The optional `defaults` object maps variable names to input values.

| Field | Allowed values |
| --- | --- |
| mapping | `draft` for provisional vocabulary, `mapped` for confirmed IRIs and paths |
| syntax | `unchecked`, `valid`, `invalid` |
| execution | `not_run`, `fixture`, `target`, `failed` |
| verification | `unverified`, `passed`, `failed` |

Target execution requires a confirmed mapping. Reset verification when inputs change. A passing fixture alone cannot confirm a mapping.

## Specify expected results

For ASK use `expected: {boolean: false}`. For SELECT use a set comparison such as `expected: {var: result, values: ["A", "B"]}`. Omit the leading question mark. Use `contains` for a subset check. The engine strips the project namespace when comparing values. For multiple columns, encode key and value together without collisions or check rows separately. Specify an expected empty set explicitly. Omit `expected` if independent evidence is unavailable. Derive expectations before running the query.

Run `python3 scripts/build.py OUTPUT --review` with Python 3 and PyYAML. Preserve manual edits first because the script rewrites `cqs/*.md`, `questions.json` and `queries/manifest.json`. The analysis [configuration](../examples/music/config.json) points to the questions array, required ontology and optional data. Each execution manifest file path is relative to its directory. A draft sets `implemented=false` and receives an overall verdict of `todo` even when expectations match. Verify the correctness of mapped queries separately.

## Reproduce the tests

Use Node.js 24 and an engine checkout with dependencies installed. These commands test the bundled example.

~~~sh
python3 scripts/build.py examples/music --review --check
python3 scripts/test_review.py
node scripts/test.mjs ../../../axioth-engine
~~~

For another case, adapt the paths, namespace, fixture and assertions. Check references with `loadProject` and `analyze`. Use `loadFiles` and `runAll` with an in-memory Oxigraph store to parse queries, execute them and compare results. Check expected rows, duplicates and missing values. Change one condition and confirm the stale expectation fails. If the engine is unavailable, leave execution marked `not_run`. Keep experiments isolated from persistent CLI stores and services.
