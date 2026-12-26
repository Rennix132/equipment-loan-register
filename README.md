# Equipment Loan Register

Individual graduation project for a single campus equipment desk. Tag `pa2-v1` captures the PA2 design and runnable desk workflow. The application supports staff sign-in, inventory and borrower administration, equipment search, checkout, return, overdue filtering and loan history. The pilot comparison and operational rollout are later milestones.

- [Task board](TASK_BOARD.md)
- [GitHub Issues](https://github.com/Rennix132/equipment-loan-register/issues)
- [Prior-work and PA1 evidence](docs/prior-work.md)
- [AI use and key prompts](docs/ai-log.md)
- [References and source URLs](docs/references.md)
- [PA2 requirements, traceability and ADRs](docs/pa2/design.md)
- [PA2 risk register, protocol and delivery plan](docs/pa2/plan.md)
- [Automated test evidence](docs/pa2/evidence/automated-tests.txt)
- [Browser evidence](docs/pa2/evidence/browser-check.json)
- [PA1 report source](docs/build_report.py)

## Run the PA2 demo

Use Python 3.13 and run these commands from the repository root in Windows PowerShell.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

On Linux or macOS, use `python3.13 -m venv .venv` and `.venv/bin/python` in the corresponding commands. The development server is intended for a local workstation with synthetic data.

Open `http://127.0.0.1:8000/`. The first seed run prints a generated local password for `demo-operator`. On subsequent runs use the existing password or run `manage.py changepassword demo-operator`. To manage assets, borrowers and permissions, create a separate admin with `manage.py createsuperuser` and visit `/admin/`. Staff with the `Equipment operators` group can use the register. `LAB_DATABASE_PATH` and `LAB_TIME_ZONE` optionally override the local database and display time zone. The default lab zone is `Asia/Almaty`.

Try the Overdue filter, search for `CAM-001`, choose a demo borrower, enter a future Astana return deadline, issue the item and confirm its return. The detail page becomes available again and retains the completed loan. The seed records are synthetic and stay in the ignored local database.

## Reproduce the tests and PoC

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe manage.py test --verbosity 2
.\.venv\Scripts\python.exe manage.py test loans.tests.CheckoutConcurrencyTests --verbosity 2
```

The test command creates a separate temporary, file-backed SQLite database. The PoC repeats a two-operator checkout race 20 times. The test fails unless every round has one created row, one rejected attempt and one open row for the item. A successful run prints `POC_RESULT trials=20 passed=20 accepted=20 rejected=20 unexpected=0`. The [saved log](docs/pa2/evidence/automated-tests.txt) shows the actual PA2 run. The reported browser check used local synthetic data.

## Restore the local repository

Download or clone the GitHub repository, then check out `pa2-v1` for the submitted snapshot. The earlier PA1 companion bundle can still be restored using `git clone equipment-loan-register.bundle equipment-loan-register`.

## Rebuild the PA1 PDF

Install the PDF dependencies with `python -m pip install reportlab pypdf`. On Windows, run `python docs/build_report.py --help` from the project directory. The script accepts the student name and ID and optional reviewer-accessible HTTPS links to the repository and board. It accepts custom font paths on other platforms. The PDF records the source-list and charter approval status described in the project evidence. Update that record after receiving actual feedback or approval.
