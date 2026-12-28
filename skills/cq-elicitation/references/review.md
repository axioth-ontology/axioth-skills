# Elicitation and expert review

## Identify candidate rules

Before opening the schema, describe the objective, actor, decision and action. Read contracts, procedures, operational records and design documents for conditions and consequences. Compare their versions and scope. Look for obligations, permissions, exceptions, approvals and deadlines. Work backward from different outcomes to identify implicit rules. A design document can describe a proposed rule without establishing that anyone approved it.

Classify each rule and question by origin.

- `explicit` means a source directly states the question or requirement.
- `derived` means the question or rule follows from a documented requirement.
- `hypothesis` means a reviewer still needs to confirm the interpretation.

Cite each document by ID and section or line. For a hypothesis, identify the clue and what the source leaves open. Support each assumption with evidence or mark it unconfirmed.

In `rules.yaml`, record each rule's ID, sources, timing, precedence, exceptions and approving authority. Mark unknown details explicitly. Hold all other inputs fixed and vary one condition. Calculate the outcome on either side of the boundary. Then apply competing rules to the same input. If both yield the same answer, find a more informative case or merge equivalent rules. Preserve conflicting sources and leave precedence open until confirmed. When revisions arrive after an event, distinguish what was known at the time from a later recalculation.

Ask the expert which outcome to choose. Ask the ontology for the affected entities and evidence. Leave approval and rejection open while the policy remains unsettled. Once confirmed, record the decision maker, source and effective date in the approval record.

## Map roles to decisions

Before inspecting query results, record each role's trigger, decision target, possible actions and source locations. For each decision, construct an ordinary case and an exception. Consider what changes across a date boundary, between versions, when sources conflict, when an indirect path is broken or when evidence is missing. Keep a separate question when the answer changes the action. For invented conditions, record a hypothesis and the reviewer responsible.

Then assess the model and data. Use `full` when all required evidence is available, `partial` when only some is observable and `blocked` when the answer cannot be derived. Track execution separately. A missing triple establishes only that the snapshot lacks that observation. Preserve intermediate entities and relations for indirect answers and both sides of a conflict. For blocked questions, list the missing inputs and competing outcomes. A diagnostic query cannot verify the original answer.

For `purpose: decision`, put the follow-up in `action`, a counterexample in `exception`, the target variable in `target` and separate supporting variables in `evidence`. Omit the leading question marks. Use `purpose: metric` and a `parent` decision ID for supporting counts. When the source explicitly bases a decision on a total, return the decision unit and criterion as well. Blocked questions skip output checks. The checker recognizes simple named SELECT variables and aliases. Validate meaning and missing rows independently.

## Test candidate questions

Compare a normal case with the smallest change that alters the answer. Explain why any dimension is irrelevant.

- **Identity and relationships.** Check namesakes, versions, identity keys, direction, duplicate rows from many-to-many joins and role-based visibility.
- **Time.** Distinguish occurrence, reporting and payment dates. Check time zones, inclusive endpoints, effective dates, delays and retroactive corrections.
- **Inference.** Separate direct observations from paths and rules. Disable a rule to test its effect. Check cycles and exceptions.
- **Exceptions and conflicts.** Test cancellations, zeros and negative values. Compare source precedence and scope.
- **Uncertainty.** Check the reference population for missing rows and values. Distinguish unknown from false. Verify units, denominators and precision.

Merge questions only when the target key, period, calculation, filters, output unit, exception handling and decision agree. Keep aliases and all citations under one ID. If one counterexample separates two answers, keep both questions and link their shared assumptions. Document uncovered roles, merge decisions and exclusions in `gap-analysis.md`.

## Prioritize expert review

In `expert-review.md`, list each unresolved decision once. Show how two interpretations change the result for the same input. Include linked IDs, sources, responsible role, alternatives, consequences and interim handling. Rank approval or payment reversals and issues blocking multiple CQs as P0, changes to individual values as P1 and rare boundary cases as P2. Move requests for files and definitions to the gap analysis. State explicitly when no choices remain open.

## Evaluate the method

Give the manual and skill-assisted workflows identical sources and time budgets. Before reviewing outputs, have an independent expert specify required CQs and critical omissions for each decision. Anonymize outputs, counterbalance review order and match questions one-to-one by meaning. Ask a third reviewer to resolve disagreements.

- **Acceptance rate.** Divide unique questions accepted unchanged or with wording edits by unique proposals reviewed. Count substantive revisions separately.
- **Recall.** Divide reference items found by all reference items. Calculate separately for required CQs and missing conditions. Record new discoveries separately.
- **Unsupported assumptions.** Divide unique assumptions lacking evidence or expert confirmation by all unique assumptions. Include implicit query defaults even when labeled hypothetical.
- **Review time.** Measure person-minutes from first reading through judgment and revision, excluding waiting. Compare totals per case and median time per accepted CQ.

Report sample sizes, numerators, denominators, unreviewed counts, versions and variation. Leave ratios undefined when the denominator is zero.
