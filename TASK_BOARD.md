# Equipment Loan Register task board

All work is owned by the sole student. P0 gates a usable or safe release, P1 completes priority scope, and P2 follows core verification. Hour allocations are planning estimates. The [delivery plan](docs/pa2/plan.md) reconciles the 150-hour course budget. The [requirements](docs/pa2/design.md) map requirements and tests to architecture components.

| ID and issue | Priority and state | Action and requirement IDs | Estimate | Dependencies | Acceptance evidence |
| --- | --- | --- | ---: | --- | --- |
| B01 [#3](https://github.com/Rennix132/equipment-loan-register/issues/3) | P0, initial slice verified | Bootstrap app, roles and staff sign-in. F-01, N-02, N-06 | 5 h | None | AT-01, AT-06 and AT-11 pass locally |
| B02 [#4](https://github.com/Rennix132/equipment-loan-register/issues/4) | P0, initial slice verified | Catalogue, borrower records, lookup and admin. F-02, N-03 | 4 h | B01 | AT-02 passes. AT-08 remains a real-data gate |
| B03 [#5](https://github.com/Rennix132/equipment-loan-register/issues/5) | P0, PoC and initial slice verified | Transactional checkout, return and history. F-03, F-04, F-06, N-01 | 8 h | B01, B02 | AT-03, AT-04 and AT-07 pass locally |
| B04 [#6](https://github.com/Rennix132/equipment-loan-register/issues/6) | P1, initial slice verified | Active and overdue inventory. F-05 | 4 h | B03 | AT-05 boundary subset passes. Expand to ten fixture states in Week 5 |
| B05 [#2](https://github.com/Rennix132/equipment-loan-register/issues/2) | P0, Week 5 | Confirm desk workflow and data gate. F-02, F-03, N-03 | 3 h | B02, supervisor availability | Dated review confirms fields and synthetic-use boundary. AT-08 recorded |
| B06 [#5](https://github.com/Rennix132/equipment-loan-register/issues/5) | P0, Week 5 | Rehearse workflow, harden error handling and expand evidence. F-03, F-04, F-05, F-06, N-01, N-02 | 12 h | B03, B04 | Full 12 workflow cases and 10 overdue fixture states, repeat AT-07 and browser checks |
| B07 [#8](https://github.com/Rennix132/equipment-loan-register/issues/8) | P1, Week 5 | Reproduce local install and rehearse backup recovery. N-04, N-06 | 3 h | B01, B03 | AT-09 and AT-11 logs obtained on a synthetic snapshot |
| B08 [#8](https://github.com/Rennix132/equipment-loan-register/issues/8) | P1, Week 6 | Integrate priority features, run repository CI and review, tag the release. F-01–F-06, N-01, N-02, N-06 | 20 h | B05–B07 | CI results, review evidence and release tag |
| B09 [#7](https://github.com/Rennix132/equipment-loan-register/issues/7) | P1, Weeks 7–8 | Run security checks, workbook comparison and pilot. N-02, N-03, N-05 | 34 h | B08 | AT-08, AT-10 and pilot report with conditions and raw outcomes |
| B10 [#8](https://github.com/Rennix132/equipment-loan-register/issues/8) | P2, Weeks 9–10 | Prepare deployment and reproduce the complete submission. N-04, N-06 | 16 h | B08, B09 | Restore evidence, install guide, complete readiness review |
| B11 [#9](https://github.com/Rennix132/equipment-loan-register/issues/9) | P0 if triggered, held | Apply persistence or schedule contingency. N-01, N-04 | 12 h | Risk trigger | Contingency decision, retests and revised schedule |

The [PA1 topic and baseline issue](https://github.com/Rennix132/equipment-loan-register/issues/1) remains in the issue history. Rows B01–B04 account for 21 h of the planned Weeks 3–4 allocation. Another 11 h cover design, risks, section review and evidence packaging. Week 5 onward accounts for 100 h including contingency. The board and issue comments record implementation status and actual checks, while the hour column records estimates.
