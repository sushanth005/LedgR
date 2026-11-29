# LedgR development instructions

1. Read this file, PROJECT_STATE.md, IMPLEMENTATION_PLAN.md, and the latest CHANGELOG.md entry.
2. Read the relevant architecture, schema, API and test documentation. Inspect files, Git status and recent commits when available.
3. Reconcile records against the checked-out code and actual test evidence. Use the plan for scope and priority. Continue the recorded unfinished task.
4. Preserve uncommitted work, working modules, naming conventions and compatible interfaces. Document significant deviations before implementing them.

## Engineering rules

- Keep `docker compose up --build` on port 3000 independent of API keys, a .env file, native tooling and provider accounts.
- Store INR in integer paise. Keep posted accounting rows immutable and balanced. Confirm the exact draft revision and commit financial writes atomically under server-side business scoping, validation and idempotency.
- Treat transcripts as untrusted input. Clarify ambiguous amounts and entities. Use explicit approval for writes. Keep raw audio, secrets and merchant data out of logs, source and fixtures. Distinguish pending UPI from independent settlement.
- Run relevant regression and acceptance tests at each phase boundary. Capture commands, results and limitations. Use TESTED only with actual evidence.

## State maintenance

Update PROJECT_STATE.md and IMPLEMENTATION_PLAN.md before major tasks and at task switches, after meaningful changes, schema/API/dependency/architecture changes, significant tests, phase completion and blockers. Update both again before handover, end of session and context loss where possible. Append significant completed work to CHANGELOG.md and update affected technical contracts and TEST_REPORT.md. Record the exact next file, action, command, expected result and dependency. Use IMPLEMENTED_UNTESTED when acceptance verification is incomplete. Never invent Git history, progress or test results.
