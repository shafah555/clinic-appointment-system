# Project report guide — CarePoint Clinic Appointment Management System

Use this as a report-writing guide. Replace every instruction in square brackets with your own actual work and screenshots.

## Chapter 1: Introduction
Explain the appointment scheduling problem, project objectives, scope, and limitations.

## Chapter 2: Requirements
Include functional and non-functional requirements, user stories, and use cases. Use the requirements in your assignment brief and verify them against the implemented demo.

## Chapter 3: Process model
Selected model: Agile Incremental. Explain why modules can be developed and tested in increments. Include your actual development iteration table.

## Chapter 4: System design
Include your UML class diagram, database/ER diagram, architecture diagram, and prototype screenshots. The implementation currently uses User, Doctor, Appointment, Bill and Notification database models. The role factory classes are demonstration domain objects.

## Chapter 5: Design patterns
Document three implemented patterns:
- Factory Method (`patterns/user_factory.py`, creational): role-specific user objects. Rejected direct role `if/else` construction because it would spread object rules through the application.
- Facade (`patterns/appointment_facade.py`, structural): a single booking workflow that checks availability and delegates notification. Rejected putting all workflow code into the Flask route because that reduced testability and reuse.
- Observer (`patterns/observer.py`, behavioral): console and database notification updates after appointment events. Rejected direct notification calls because they create tight coupling and make adding channels harder.

Add the UML class diagram from `docs/architecture.mmd` and explain one rejected alternative for each pattern.

## Chapter 6: Implementation
Add screenshots of the home page, doctor list/search, booking form, appointments, billing and notifications. Explain the main routes and database persistence.

## Chapter 7: Testing
Explain RED-GREEN-REFACTOR. Add actual Pytest output, test cases, coverage report, mock usage and Selenium results. Do not invent test counts or coverage percentages.

## Chapter 8: Configuration management and CI
Add the repository link, branch list, meaningful commits, one PR with an actual approval, a separate PR with an actual **Request changes** review and follow-up, a real merge conflict and its resolution, plus a GitHub Actions run. Describe what happened and link to the PRs; a checklist or an unreviewed merged PR is not review evidence. See `docs/CONTRIBUTING.md` for the workflow.

### Evidence currently in the repository

- PR [#1](https://github.com/shafah555/clinic-appointment-system/pull/1) is merged, but it has no recorded reviews. Do not count it as an approved review.
- A deliberate merge-conflict exercise was performed between `docs/review-evidence-workflow` and `demo/conflict-alternate`. Both branches changed the pull-request guidance paragraph in `README.md`, so Git reported a content conflict. The resolution combined the focused-branch and meaningful-commit guidance from one side with the test, PR-description, and independent-review guidance from the other. Validation after resolution: `git diff --check` passed and `python -m pytest` reported 14 passed and 2 skipped (the opt-in Selenium tests).
- Complete the remaining PR review evidence with a collaborator; do not invent review activity or conflict details.

## Chapter 9: Self-directed learning
Explain OpenAPI/Swagger. Import `openapi.yaml` into Swagger Editor, inspect and improve the specification, and document what you learned. The project includes a starter OpenAPI document, not a full interactive Swagger server.

## Chapter 10: Reflection and conclusion
Write a 500–700 word reflection based on what you actually did, challenges, resources evaluated, lessons learned, and the next skill you plan to learn.

## Screenshot checklist
- [ ] Home page
- [ ] Doctor directory and search
- [ ] Appointment booking
- [ ] Duplicate slot rejection
- [ ] Appointment status update
- [ ] Billing invoice
- [ ] Notification centre
- [ ] Database in Neon
- [ ] UML and ER diagrams
- [ ] Pytest and coverage output
- [ ] Selenium run
- [ ] Git branches and commits
- [ ] Accepted and revised/rejected pull requests
- [ ] Merge conflict and resolution
- [ ] GitHub Actions result
- [ ] OpenAPI/Swagger Editor
- [ ] Render deployment dashboard and live URL

## Viva talking points
Explain why the project uses an incremental process, where each pattern appears, how duplicate appointments are prevented, why tests use an isolated database, what GitHub Actions checks, and what OpenAPI adds.
