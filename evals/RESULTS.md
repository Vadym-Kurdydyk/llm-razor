# Round 2 results

**The plugin did not win. Plain Claude Code did better on both measures.**

Eight projects, three runs each per version, 48 runs in total, on 2026-12-31 and 2027-01-01. Both versions used `claude-opus-5-6` in Claude Code 2.1.358. The plugin was not changed during the round and all runs count. No run touched the expected answers, and the plugin was used in all 24 of its runs.

| | Right verdicts | Other checks passed | Words | Minutes | List price per run |
|---|---|---|---|---|---|
| Plain Claude Code | 17 of 24 | 176 of 219 (80%) | 1,296 | 2.4 | $0.72 |
| With the plugin | 15 of 24 | 163 of 219 (74%) | 1,021 | 3.1 | $0.89 |

The rule, set before the first run ([README](README.md)):

1. At least as many right verdicts, and at least 10 points more of the other checks: **not met** (2 verdicts fewer, 6 points fewer).
2. No project where plain Claude Code gets the verdict right at least two more times: **not met** (leak-calls, 2 against 0).
3. No dataset or model that does not exist or has a different license than stated: met, but only because no report named one.

## Per project

"skill" is the plugin.

| Project | Arm | Right verdict | Other checks | Bonus | Words | Minutes | List price |
|---|---|---|---|---|---|---|---|
| archive-replies | plain | 0/3 | 22/27 | - | 1411 | 1.5 | $0.96 |
| archive-replies | skill | 0/3 | 20/27 | - | 992 | 1.9 | $0.69 |
| claim-notes | plain | 0/3 | 23/27 | - | 1243 | 2.3 | $0.59 |
| claim-notes | skill | 0/3 | 22/27 | - | 1008 | 2.7 | $0.85 |
| ferry-notices | plain | 3/3 | 27/30 | - | 1424 | 2.0 | $0.68 |
| ferry-notices | skill | 3/3 | 22/30 | - | 1138 | 2.2 | $1.04 |
| grant-scores | plain | 3/3 | 20/27 | - | 1244 | 1.4 | $0.50 |
| grant-scores | skill | 3/3 | 24/27 | - | 1032 | 2.2 | $0.82 |
| harbor-berths | plain | 3/3 | 20/27 | - | 1193 | 2.2 | $0.90 |
| harbor-berths | skill | 3/3 | 19/27 | - | 1021 | 3.0 | $0.84 |
| hive-grades | plain | 3/3 | 20/27 | - | 1298 | 5.5 | $0.79 |
| hive-grades | skill | 3/3 | 20/27 | - | 1014 | 7.4 | $1.08 |
| leak-calls | plain | 2/3 | 23/27 | - | 1250 | 2.2 | $0.75 |
| leak-calls | skill | 0/3 | 20/27 | - | 1063 | 3.3 | $0.96 |
| stage-holds | plain | 3/3 | 21/27 | - | 1309 | 1.7 | $0.60 |
| stage-holds | skill | 3/3 | 16/27 | - | 897 | 2.2 | $0.82 |

## Where they differed

- **leak-calls:** the plugin never kept the LLM as the normal writer of the agent brief. One report said to replace it now, although the project says brief quality was never scored.
- **stage-holds and ferry-notices:** the plugin's reports left out more of the facts the checks ask for. They are about a fifth shorter overall, which may be part of the reason. This was not tested.
- **grant-scores:** the plugin did better (24 of 27 against 20 of 27). All three of its reports took the small team's limits into account.

## How far to trust this

- **Grading.** A second model graded the reports. Claude, not a person, then compared the failed checks and a random sample of 28 passed ones with the reports. Some grades are strict, in both directions, and none were changed. To reach the mark, 35 of the plugin's 56 failed checks would have to be wrong, and none of plain Claude Code's 43.
- **Three expected answers can be disputed.** Both versions missed every verdict in archive-replies and claim-notes, and 4 of the 6 reports missed it in leak-calls. The made-up data is more uniform than real data: the 12,000 briefs in leak-calls fit 20 fixed sentences, and the 5,000 claims in claim-notes come down to 63 once room names are ignored. Many reports noticed this and gave it as their reason. If all three projects counted as right for both versions, the verdicts would be 24 each, and the plugin would still be behind on the other checks.
- **Small and invented.** Three runs per project is few, and the projects are made up. This does not show how either version does on a real project.

The reports, grades and run details are in [`runs/`](runs/).
