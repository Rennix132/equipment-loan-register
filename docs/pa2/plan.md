# PA2 risk, evaluation and delivery plan

## Week 3 risk register and Week 4 update

Owner for each risk is the sole student. Probability estimates are planning judgments. Low 15% (rank 1), medium 35% (rank 2), high 60% (rank 3). Impact 1 is minor, 2 is 3–8 hours or moderate rework, and 3 is more than 8 hours or material integrity/privacy impact. Rating is rank × impact. Scores 1–2 are low, 3–4 moderate, and 6–9 high. Effort impacts are estimates, not actuals.

| Risk | Cause and consequence | Probability, impact, rating | Response, mitigation and trigger |
| --- | --- | --- | --- |
| R1 Technical | Simultaneous checkouts on one asset or SQLite lock contention could interrupt issuance or corrupt custody. | Pre-PoC 35%, 3, 6 high. Residual 15%, 3, 3 moderate. Up to 12 h rework, expected 1.8 h at 15%. | Mitigate with partial uniqueness, short transactions and AT-07. Trigger on any duplicate or more than one timeout in 20 pairs. Switch to contingency below. |
| R2 Schedule | Solo workload could delay a demonstrable flow and documentation. | 35%, 2, 4 moderate. Up to 8 h. | Freeze Week 5 Must scope, review mid-week. Trigger if 5 h behind plan or the core flow fails by mid-week. Move optional polish to Week 6 and borrow reserve hours. |
| R3 Resource | Suitable desk volunteers may be unavailable, reducing evidence for efficiency. | 35%, 2, 4 moderate. Up to 6 h delay. | Book Week 7 slots. If fewer than four confirmed 48 h before the pilot, run and label an exploratory developer pilot and report the reduced evidence. |
| R4 Cost | A required hosted demo could exceed a local zero-cost setup. | 15%, 2, 2 low. Planning cap 8,000 KZT, exposure 0.15 × 8,000 = 1,200 KZT. | Avoid paid hosting in scope and use existing hardware. Trigger when hosted demo becomes mandatory and free institutional hosting is unavailable. Review the cap with the supervisor before spending. |
| R5 Data/privacy | Importing real names or copying the database could disclose personal data. | 15%, 3, 3 moderate. Policy impact dominates effort. | Use synthetic data and ignored DB files. Trigger on any real-data request or suspected disclosure. Stop import or release, verify approved storage and access, and escalate to institution. |
| R6 Access/security | A role or configuration mistake could permit unauthorized reading or writes. | 35%, 3, 6 high. | Default to gated routes, POST and CSRF and exercise AT-01/AT-06. Trigger on any unexpected 2xx or mutation by a disallowed identity. Block the affected release until fixed and verified. |
| R7 Recovery | File corruption or an inconsistent copy could destroy the loan history. | 15%, 3, 3 moderate. | Rehearse stopped backup and test restore. Trigger on restore mismatch or failed integrity check. Keep an earlier snapshot and repeat AT-09. |

R4 assumes at most two optional months at a planning rate of 4,000 KZT/month. This is an unverified ceiling for deciding whether hosting can fit the plan, rather than a quoted price. Required cash spend under the local plan is 0 KZT. No monetary figure is defensible for privacy loss, lost custody evidence or participation. Effects are described as severity or estimated rework.

## Evaluation protocol

- Fixture provenance. Generate synthetic matched variants A and B. Each contains 200 assets, 60 borrowers, 300 closed loans and 40 open loans (12 overdue), with exactly one active loan per tagged item. Freeze a UTC reference clock, record its local display and save seed, fixture hash, and expected answers or set. Reserve the timed variants and answer key for evaluation. Use a separate practice set.
- Baseline. Workbook sheets Assets, Borrowers and Loans support dropdown validation, active filter and overdue formula for blank return and due before the fixed clock. Trial starts from both tools already open on the same computer. Use the same input values, desk instructions and equally long practice. Reset to clean equivalent variants before each run. Two participants use app first and two workbook first. Each executes two checkout, two return and one overdue lookup task in each condition.
- Measure. Start at prompt presentation. Stop on submission or a saved result. Then compare saved fields or the exact overdue tag/borrower set with the answer key. Log trial, variant, tool, anonymous participant number, task, time in seconds, correction/error count and completion. Report median successful time per task type and tool, plus error and failed counts. Percentage improvement is `(workbook median − app median) / workbook median × 100`. Target overdue improvement ≥25%, checkout/return medians no higher, and no increase in errors or failures.
- Functional targets. PA1 required 12/12 core scenarios, 20/20 parallel attempts, exact overdue sets in all ten fixtures and six access checks. AT-07 and the initial AT-01 set have been run. The ten-test automated run does not stand in for the future 12-case workflow grid or the full overdue fixture suite. AT-09 tests snapshot restoration separately.

## Course and sprint plan

| Weeks | Estimated hours | Work and milestone |
| --- | ---: | --- |
| 1–2 | 18 | PA1 allocated effort for charter, evidence and review. |
| 3–4 | 32 | 21 h for B01–B04 and 11 h for requirements/design, risk review and evidence/report. PA2 and PoC. |
| 5 | 18 | B05–B07. Midterm sequence: sign in, search, checkout, conflict, return, history and initial evidence. |
| 6 | 20 | B08. Priority feature integration, CI, review and tagged Assignment 3 release. |
| 7 | 18 | B09. Expand tests, privacy/security check and pilot preparation. |
| 8 | 16 | B09. Collect pilot data, analyse medians and errors, Assignment 4 report. |
| 9 | 10 | B10. Deployment and recovery documentation, reproducibility. |
| 10 | 6 | B10. Endterm demo and readiness review. |
| Reserve | 12 | B11. Spend only on triggered contingency. |
| Total | 150 | 50 h allocated through PA2 and 100 h allocated after PA2 including reserve. |

Week 5 sprint. One student owns all steps. B05 (3 h) verifies workflow and review gate. B06 uses 5 h for the checkout/return/error rehearsal, 3 h for complete workflow and overdue fixture expansion, and 4 h for keyboard/mobile walkthrough and repeat of AT-07. B07 (3 h) records a clean reproduction and restore rehearsal. Demonstration is complete once a fresh start reproduces the sequence, 12/12 functional cases and exact overdue sets pass, and evidence is committed. Dependencies are a verified PA2 slice and synthetic inputs. A supervisor response gates use of real data.

Critical contingency (R1). When a duplicate or repeated lock timeouts appear, pause unrelated work. Use up to 4 h to reproduce and inspect the write path, then use up to 8 h to trial institutional or local PostgreSQL, adapt error handling and rerun AT-03/04/07/09. Defer polish if the 12 h reserve is consumed. Preserve the same core user flow and database uniqueness rule with a different datastore container. Local PostgreSQL on existing hardware adds no planned paid cost. Any hosted option needs a separate approved cost decision.
