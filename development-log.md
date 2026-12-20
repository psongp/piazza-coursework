\# Development Log



\## Milestone 1 - Initial Project Setup



Date: 9 December 2026



\### Work Completed



\- Inspected the existing Git repository.

\- Verified the FastAPI application and its dependencies.

\- Tested the /health endpoint and received HTTP 200 OK.

\- Removed unnecessary debugging code.

\- Updated .gitignore to exclude local databases, environment files and temporary files.

\- Created the initial README.



\### Key Decisions



\- Use pinned dependencies to support reproducibility.

\- Exclude local databases and sensitive configuration from version control.

\- Use GitHub to transfer development work between laptops.



\### Sources and Assistance



\- Advanced Cloud Computing teaching materials.

\- ChatGPT: Python explanations, repository inspection, Git guidance and documentation assistance.



\### Related Commit



Pending first commit.

## Milestone 2 - Application Development (Completed)

Date: 20 December 2026

Work completed:
- Implemented reactions, including repeated reactions and switching.
- Implemented comment creation and retrieval.
- Implemented expiry checks for reactions and comments.
- Implemented most-active post ranking.
- Added database check constraints and foreign key enforcement.
- Completed implementation of all nine required API endpoints.

Verification:
- Manually exercised reaction creation, repetition and switching.
- Successfully created comments.
- Verified most-active post retrieval and empty results.
- Verified foreign key enforcement using a temporary database.

Sources and assistance:
- ACC Week 3 and Week 4 teaching materials.
- ChatGPT: implementation guidance, debugging and verification.

Remaining work:
- Automated unit and API integration tests.
- Docker containerisation and VM deployment.
- Kubernetes deployment and persistence verification.
- Technical report.