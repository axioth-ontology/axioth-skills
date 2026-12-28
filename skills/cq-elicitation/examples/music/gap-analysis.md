# Coverage of the synthetic settlement case

CQ-01 combines the two formulations in brief.md §1 because they share a track, month, gross amount and action. CQ-02 separately identifies the keys C02 and D so a reviewer can request missing submissions. CQ-03 models a conditional deduction that §3 leaves unresolved. Actual payment is outside scope.

| Question | Observations | Model coverage and next step |
| --- | --- | --- |
| CQ-01 | B has 50 + 50 daily against 90 monthly. E has 0 + 0 and matches. | Each Statement represents one expected track record for a single usage month. Multiple months require track IDs, usage dates, payment dates and month keys. |
| CQ-02 | C totals 80 against 80 but lacks C02. D lacks a monthly amount. | The due relation enumerates expected days. Compare it with an independent calendar to catch missing schedule entries. |
| CQ-03 | Only A has a known fee. | A fee alone cannot establish whether it was deducted. Add the applicable rule and effective dates. |

Inference uses explicit relationships, sums and counts. Refer the timing conflict in §4 and the fee uncertainty in §3 to experts. Each amount is a single integer. Summing distinct amounts would collapse B’s equal submissions to 50. Before handling revisions or multiple submissions, establish version selection rules and verify daily uniqueness. All results apply only to the synthetic snapshot.
