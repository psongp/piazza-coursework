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

## Milestone 3 - Automated Testing

Date: 20 December 2026

Work completed:
- Implemented pytest unit and API integration tests.
- Configured isolated temporary SQLite databases.
- Covered required scenarios TC01-TC20.
- Introduced a controllable clock for deterministic expiry testing.
- Refactored business rules to support direct unit testing.
- Verified database persistence across application recreation.

Results:
- 11 API integration tests passed.
- 3 unit tests passed.
- No failed or skipped tests.
- One non-blocking httpx deprecation warning.

Evidence:
- test-matrix.md
- evidence/03-testing/pytest-results.txt

Sources and assistance:
- ACC teaching materials.
- ChatGPT: guidance on test implementation, code refactoring, debugging and verification.

## Milestone 4 - Containerisation and VM Deployment

Date: 20 December 2026

Work completed:
- Created a Dockerfile, .dockerignore and example configuration.
- Built and tested the Docker image locally.
- Configured persistent database storage using a Docker volume.
- Published version 1.0.0 to Docker Hub.
- Deployed the published image to the GCP lab-5 VM.
- Verified external API access from Google Cloud Shell.

Issues encountered:
- Initial external requests from the Legion timed out.
- Verified Docker port binding and GCP firewall configuration.
- Successfully accessed the VM after allowing the Cloud Shell source IP.

Image:
awesomeisawesome/piazza:1.0.0

Digest:
sha256:2c0d7f72de739a1ae5e19304d176740174f0840206232481c47d514a59d7bbfc

Sources and assistance:
- ACC Week 6 teaching materials.
- ChatGPT: deployment guidance, debugging and verification.

## Milestone 5 - Kubernetes Deployment

Date: 20 December 2026

Work completed:
- Created a single-node GKE cluster.
- Deployed Piazza with one replica and the Recreate strategy.
- Configured a LoadBalancer Service, ConfigMap, Secret and PVC.
- Verified the API through the external Service address.
- Created a post and deleted the original application Pod.
- Retrieved the same post from the replacement Pod.
- Published and deployed version 1.0.1 with updated API metadata.
- Verified that the stored post remained accessible.
- Removed the coursework cloud resources after verification.

Results:
- Original Pod replaced successfully.
- PVC and stored post retained during replacement and update.
- All 14 local automated tests passed after the version change.

Image:
awesomeisawesome/piazza:1.0.1

Digest:
sha256:90bd170a7aea0f5b7a06d53e740ef901cd0fa8aaf09378185f7ef48f30ec72ea

Sources and assistance:
- ACC Kubernetes teaching materials.
- ChatGPT: deployment guidance, debugging and verification.