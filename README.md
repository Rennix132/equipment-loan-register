# Equipment Loan Register

Individual graduation project proposal for a single campus equipment desk. PA1 covers the charter, comparison of existing solutions, baseline and acceptance targets. Implementation and evaluation are planned course work.

- [Task board](TASK_BOARD.md)
- [GitHub Issues](https://github.com/Rennix132/equipment-loan-register/issues)
- [Prior-work and PA1 evidence](docs/prior-work.md)
- [AI use and key prompts](docs/ai-log.md)
- [References and source URLs](docs/references.md)
- [Report source](docs/build_report.py)

The course artifacts were prepared in this repository. Git history records their creation under the assistant's identity. The student should record their own review, feedback and subsequent work in their own commits.

## Restore the local repository

Extract the companion ZIP and run `git clone equipment-loan-register.bundle equipment-loan-register` from the extracted directory. Then use `git -C equipment-loan-register log --oneline` to inspect the history. The ZIP also contains a readable copy of the tracked files.

## Update the submission PDF

Install the PDF dependencies with `python -m pip install reportlab pypdf`. On Windows, run `python docs/build_report.py --help` from the project directory. The script accepts the student name and ID and optional reviewer-accessible HTTPS links to the repository and board. It accepts custom font paths on other platforms. The PDF records the source-list and charter approval status described in the project evidence. Update that record after receiving actual feedback or approval.
