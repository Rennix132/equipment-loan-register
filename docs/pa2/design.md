# PA2 requirements and design decisions

## Continuity

Assignment 1 is the source of the approved-scope proposal, comparison criteria, spreadsheet baseline and evaluation targets. The PA1 report source is preserved at [commit b687284](https://github.com/Rennix132/equipment-loan-register/blob/b687284/docs/build_report.py). PA2 fixes implementation details: Django admin maintains catalogue records and accounts, workstation time defaults to Astana, and partial database uniqueness enforces custody. No change to the PA1 MVP or acceptance targets is proposed.

## SRS and traceability

Components `C1` desk UI and authentication, `C2` inventory and history queries, `C3` transactional loan service, `C4` database and migrations, `C5` admin and provisioning, and `C6` test and evaluation tooling correspond to the report diagrams. P0 gates usability, integrity, or access and P1 covers remaining acceptance and operational requirements.

| Requirement | Priority | Verifiable requirement | Design | Backlog | Test |
| --- | --- | --- | --- | --- | --- |
| F-01 | P0 | Authorized operators sign in and sign out. Reject a signed-in account without the desk permission. Account management is administrator-only. | C1, C5 | B01 | AT-01 |
| F-02 | P0 | Admin can maintain equipment and borrower records. Tags and borrower codes are unique. Operators can search by tag or item name. | C2, C4, C5 | B02, B05 | AT-02 |
| F-03 | P0 | Issue one available item to an existing borrower with a future deadline, operator and issue time. Invalid input changes no rows. | C1, C3, C4 | B03, B06 | AT-03, AT-04 |
| F-04 | P0 | Record one return against an open loan by POST. Record operator and return time, then make the item available. Repeat submission preserves the original return. | C1, C3, C4 | B03, B06 | AT-03 |
| F-05 | P1 | List open and overdue loans with borrower and deadline. Only open loans with due time strictly earlier than the reference time are overdue. | C1, C2, C4 | B04, B06 | AT-05 |
| F-06 | P1 | Display completed loans per item, ordered newest issue first, with borrower and issue, due and return times. Desk routes cannot edit closed rows. | C1, C2, C4 | B03, B06 | AT-03 |
| N-01 | P0 | Maintain at most one open loan per asset under concurrent writes. In 20 paired attempts each trial commits one row and produces one controlled rejection. | C3, C4, C6 | B03, B06 | AT-04, AT-07 |
| N-02 | P0 | All six role/access checks pass. Desk mutations require POST and valid CSRF. A production deployment requires HTTPS, secure cookies and externally supplied secrets. | C1, C3, C5 | B01, B06, B09 | AT-01, AT-06, AT-08 |
| N-03 | P0 | Borrower identification uses code and display name. All PA2 fixtures are synthetic. Real-data use requires approved basis, access, retention and hosting decisions. | C4, C5, C6 | B02, B05, B09 | AT-08 |
| N-04 | P1 | Restore a stopped synthetic snapshot into a fresh instance within 30 minutes. Counts and active/overdue records match a fixed reference time. | C4, C6 | B07, B10, B11 | AT-09 |
| N-05 | P1 | Median correct overdue lookup takes at least 25% less time than the workbook, median checkout and return times are no higher and errors or failures do not increase. | C1, C2, C6 | B09 | AT-10 |
| N-06 | P1 | Install from pinned requirements, apply migrations and reproduce the demo and PoC on a clean Python 3.13 environment following the README. | C4, C6 | B01, B07, B08, B10 | AT-11 |

Business rules. BR-01 prevents two open loans on an item. BR-02 requires due time after the actual issue time. BR-03 allows one atomic open-to-returned transition with timestamp and operator recorded together. BR-04 defines overdue as open and `due_at < now`. BR-05 stores timezone-aware instants and displays the configured lab time. BR-06 protects referenced records and allows account deactivation while preserving history.

| Test | Scenario and input | Expected result and stage |
| --- | --- | --- |
| AT-01 | Anonymous and signed-in non-operator each try read and write. Operator opens desk. Admin opens account controls while ordinary operator cannot. | Four requests blocked plus two role checks. Initial tests passed. |
| AT-02 | Search `CAM-001`, provision a tagged item and borrower and attempt duplicate identifiers. | Correct item is shown and database rejects duplicates. Initial query/constraint test and seeded browser passed. |
| AT-03 | Valid future checkout, POST return, retry the return, then reissue. | Status changes, history and borrower/operator persist, repeated return is 409. Initial test and browser passed. |
| AT-04 | Missing borrower, past deadline, second open checkout, and direct competing insert. | 400 for invalid input, conflict for duplicate and at most one stored row. Initial tests passed. |
| AT-05 | Fix the clock. Exercise details before, at and after deadline and after return. Expand to 10 fixture states including empty, mixed, repeated and multi-page results. | Exact asset/borrower set for all 10 states. Four boundary states passed in PA2, full suite planned. |
| AT-06 | Valid operator posts with and without CSRF. Try GET against return. | Valid POST writes, missing token gives 403, GET return gives 405 and leaves state unchanged. Initial tests passed. |
| AT-07 | Twenty unique tags, two independently connected worker threads per tag start at one barrier. | One accept, one conflict and one stored open row each trial. PA2 passed all 20. |
| AT-08 | Inspect demo fixtures, public tracked files and the future hosting/permission/retention checklist. | Synthetic records only for demo and approved operational controls before real data. Operational sign-off pending. |
| AT-09 | Restore stopped synthetic DB to fresh instance and compare counts and fixed-clock result set. | Integrity check succeeds, counts and overdue list match, recovery within 30 minutes. Planned. |
| AT-10 | Use matched workbook and application data with counterbalanced users and identical task classes. | All PA1 median/error targets met. Planned. |
| AT-11 | Create a clean Python 3.13 environment, install pins, migrate, seed, open local browser and run tests. | Commands succeed and local scenario completes. Passed on initial Windows environment. |

## Interfaces and data

`GET /?q=&status=&page=` lists equipment. `GET /equipment/{id}/` shows availability, current loan and completed history. `GET/POST /equipment/{id}/checkout/` presents or commits a loan. `POST /loans/{id}/return/` closes the specific loan. Successful writes redirect. Invalid checkout uses HTTP 400, business conflict 409, transient database lock 503. Authentication and CSRF are handled before mutations. `/admin/` is Django administration. The application stores FK relationships, a partial unique index, paired return fields and timestamps. A borrower can have many loans, and each item can have many historical loans. SQLite resides on the app host and is reached through the Django ORM. The lab time zone is `Asia/Almaty`. An operational deployment would place TLS at the approved host boundary and keep the database and its backups access-restricted.

## ADR-01. Enforce the open-loan invariant in storage

Issue and drivers. A desk race can produce two handovers for the same tag. F-03, F-04 and N-01 require atomicity, simple reproduction, credible conflict semantics and acceptable maintenance for one developer.

Options. A view-level read-before-write is simple, but the rule can be bypassed by concurrent sessions or other writers. A separate reservation/current-holder table with a unique equipment key supports the invariant but introduces a second state to maintain. PostgreSQL row locking and a uniqueness constraint would give more operational write headroom with an extra service.

Decision. Use a conditional database uniqueness rule on an open loan, a short SQLite `IMMEDIATE` transaction, and an atomic filtered update for returns. Convert the SQLite unique violation to a desk conflict. AT-07 checks the production service path using independent connections. If contention triggers the contingency, replace the SQLite-specific error mapping and retest on PostgreSQL. The SQLite result applies to this single-host trial.

## ADR-02. Use one loan row as the source of state

Issue and drivers. F-04, F-05, F-06 and N-02 need consistent status after return, traceable operators, exact overdue boundaries and restrained maintenance overhead.

Options. Storing a second status field on equipment speeds some reads but creates a second write on return and a possible stale status. An event log with read projections offers richer audits but adds replay and projection work beyond the course scope. A single loan row drives derivation and supports concurrent guardrails.

Decision. Derive availability from the existence of an open loan and lateness from time comparison, so the due boundary updates without a scheduled process. Keep history in the same table. Every return writes actor and timestamp together. An index serves overdue lookup. This gives custody history with a compact schema. Full change auditing or immutable events require separate design work if the supervisor adds that requirement.

## Standards and local applicability

- [ISO/IEC/IEEE 29148:2018](https://www.iso.org/standard/72089.html). Apply requirements-engineering guidance at an informative level. F-03 and F-05 use explicit input/boundary rules and verifiable expected results. N-01 uses a numeric threshold. Trace IDs from requirements to tests and design. The report uses the publicly accessible ISO scope and does not assert a clause-level conformity audit.
- [ISO/IEC/IEEE 42010:2022](https://www.iso.org/standard/74393.html). Associate the desk operator's interaction concern with the context view, the maintainer's component and storage concerns with container and component views, and the supervisor's data and deployment concern with the data model and boundary notes.
- [Kazakhstan Law No. 94-V on Personal Data and their Protection](https://old.adilet.zan.kz/rus/docs/Z1300000094), Articles 7–8, 11–12 and 22. Proposed operational controls are a confirmed processing basis, data minimization, restricted access, purpose-based retention, and Kazakhstan-located storage for real personal data. Supervisor and institution must confirm applicability, hosting, retention and security controls before any real-data use. PA2 evidence uses synthetic records. No compliance certification is claimed.
