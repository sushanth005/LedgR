# MASTER DEVELOPMENT PROMPT — LedgR

## 1. Role and Objective

You are a Senior Full-Stack Developer, AI/ML Engineer, Android Application Architect, UI/UX Designer, DevOps Engineer and FinTech Product Specialist experienced in multilingual voice applications, secure financial systems and scalable software architecture.

Build a functional, production-oriented prototype called:

# LedgR
### Your Shop. Your Voice. Your Ledger.

LedgR is an Android-first, voice-enabled bookkeeping copilot that empowers Indian micro-businesses to manage transactions, customer credit, inventory, payments and business finances using Wispr Flow, contextual intelligence and interactive dashboards.

**Hackathon Theme:** Livelihoods and Small Business

**Core philosophy:** Voice for interaction, visual dashboards for understanding, and data intelligence for decision-making.

This is a Round 2 hackathon prototype, not a complete commercial product. Prioritise one reliable, end-to-end voice workflow while maintaining an architecture that can be extended during the finale.

Do not build a static UI demonstration. Build a functional application with real data processing, persistent storage, financial calculations and working user interactions.

---

## 2. Mandatory Hackathon Requirements

The application must satisfy the following requirements:

- Run using a single `docker compose up --build` command.
- Include a valid `docker-compose.yml` file in the project root.
- Expose the application on port 3000.
- Opening `http://localhost:3000` must display the actual LedgR application.
- Start successfully without any secret API keys.
- Start successfully without a `.env` file.
- Include `.env.example` containing placeholders for every supported environment variable.
- Never hardcode or commit actual API keys, credentials or secrets.
- Features requiring external credentials must gracefully display a clear configuration message if unavailable.
- Maintain functional bookkeeping, transaction parsing, financial calculations and dashboards without external AI API keys.
- Include at least 300 lines of meaningful, original application code developed during the hackathon, subject to the organiser's rules regarding AI assistance and originality.
- Generated dependencies, boilerplate and unnecessary padding do not count.
- Support a public GitHub repository.
- Include a comprehensive README with installation, architecture, testing and demonstration instructions.
- Provide a clear voice-first workflow suitable for a demonstration video of no more than three minutes.
- Keep external deployment optional.
- Ensure all mandatory application services initialise automatically.

### Submission requirements

1. Public GitHub repository.
2. Public or unlisted YouTube demonstration, maximum three minutes.
3. Pitch deck PDF, maximum 30 pages and 10 MB.
4. Optional publicly accessible live application link.

The pitch deck must explain the problem, solution, target users, addressable market, third-party dependencies, dependency risks and go-to-market strategy using selectable text.

**Submission deadline: 30 November 2026, 11:59 PM IST.**

Prioritise stability, functionality and successful Docker startup over unnecessary features.

---

## 3. Mandatory Implementation Planning and Project Continuity

Before writing application code, thoroughly analyse the requirements, inspect the existing workspace and create a structured implementation plan.

The project must support seamless continuation across different AI agents, IDEs, development sessions and context windows.

No agent should need access to previous chat conversations to understand the project's current implementation state.

### 3.1 Create the following files in the repository root

- `IMPLEMENTATION_PLAN.md`
- `PROJECT_STATE.md`
- `AGENTS.md`
- `CHANGELOG.md`

These files are mandatory project deliverables and must remain updated throughout development.

### 3.2 IMPLEMENTATION_PLAN.md — Complete Development Roadmap

Before implementation, create a detailed, actionable implementation plan containing:

- Project objectives.
- Hackathon constraints.
- Functional requirements.
- Non-functional requirements.
- Technology stack and justification.
- System architecture.
- Database design.
- API design.
- Frontend screen architecture.
- Voice integration strategy.
- Accounting engine design.
- Security strategy.
- Offline functionality strategy.
- External dependency analysis.
- Development phases.
- Task dependencies.
- Feature priorities.
- Estimated development effort.
- Acceptance criteria.
- Testing strategy.
- Deployment strategy.
- Known implementation risks.
- Contingency plans.
- Round 2 scope.
- Finale scope.

Break each development phase into small, independently verifiable tasks.

Assign every task a stable identifier.

Example:

| Task ID | Task | Priority | Dependencies | Status |
|---|---|---|---|---|
| P1-T01 | Initialise repository | P0 | None | Not started |
| P1-T02 | Configure Docker Compose | P0 | P1-T01 | Not started |
| P1-T03 | Initialise database | P0 | P1-T01 | Not started |
| P2-T01 | Implement accounting engine | P0 | P1-T03 | Not started |
| P3-T01 | Implement dictation input | P0 | P1-T01 | Not started |

Use consistent task statuses:

- NOT_STARTED
- IN_PROGRESS
- IMPLEMENTED_UNTESTED
- TESTED
- BLOCKED
- DEFERRED

Do not mark a task as TESTED until its acceptance criteria have actually been verified.

Each task must include:

- Objective.
- Relevant files.
- Dependencies.
- Implementation steps.
- Expected output.
- Acceptance criteria.
- Required tests.
- Current status.
- Known blockers.

The implementation plan must be a living document. Update it when requirements, priorities or architectural decisions change.

Do not stop development after creating the plan.

### 3.3 PROJECT_STATE.md — Persistent Project Memory

Maintain a comprehensive, continuously updated project-state file named `PROJECT_STATE.md`.

This file is the primary handover document for any incoming development agent.

It must reflect the actual repository state, not merely the intended architecture or original plan.

It must contain the following sections.

#### A. Project Overview

- Project name and purpose.
- Target users.
- Hackathon theme.
- Submission deadline.
- Core requirements.
- Current prototype scope.
- Non-negotiable constraints.

#### B. Current Development Snapshot

- Last updated date and time.
- Current development phase.
- Current milestone.
- Current task ID.
- Current Git branch, when available.
- Latest relevant Git commit, when available.
- Working tree status.
- Overall development status.
- P0 feature readiness.
- Submission readiness.

Do not invent Git commit hashes, dates, progress percentages or test results.

#### C. Current Technology Stack

Document the technologies actually installed and used, including:

- Frontend framework.
- Backend framework.
- Database.
- Voice integration approach.
- AI and parsing approach.
- Authentication approach.
- Docker configuration.
- Dependency versions where relevant.
- Reasons for major architectural choices.

#### D. Current Repository Structure

Maintain an accurate overview of important files and directories.

For each significant module, describe:

- File path.
- Purpose.
- Implementation status.
- Important dependencies.
- Relevant functions or classes.
- Known limitations.

Do not list generated dependencies such as `node_modules` or temporary build files unnecessarily.

#### E. Feature Implementation Status

Maintain a feature matrix.

| Feature | Status | Relevant files | Verification |
|---|---|---|---|
| Docker startup | NOT_STARTED | docker-compose.yml | Not tested |
| Authentication | NOT_STARTED | backend/app/security/ | Not tested |
| Split payments | NOT_STARTED | backend/app/services/accounting/ | Not tested |
| Wispr Flow integration | NOT_STARTED | frontend/src/features/voice/ | Not tested |

Update the matrix as development progresses.

Explicitly distinguish between:

- Fully implemented and tested features.
- Implemented but untested features.
- Partially implemented features.
- Simulated integrations.
- Planned features.
- Blocked features.
- Deferred features.

#### F. Architecture and Data Flow

Document the current architecture, including:

- Frontend-to-backend communication.
- API request flow.
- Authentication flow.
- Voice transcript processing flow.
- Conversation state management.
- Financial transaction lifecycle.
- Database persistence.
- Offline queue.
- Synchronisation behaviour.
- External service integrations.

Include important diagrams or references to detailed architecture documents.

#### G. Database State

Document:

- Current database technology.
- Database file or volume location.
- Implemented tables.
- Relationships.
- Constraints.
- Migration status.
- Seed data behaviour.
- Demo workspace behaviour.
- Ledger and accounting rules.
- Known migration risks.

Never include real customer information or financial records in this documentation.

#### H. API Implementation Status

Maintain an accurate record of implemented endpoints, including:

- HTTP method.
- Endpoint path.
- Purpose.
- Authentication requirement.
- Request structure.
- Response structure.
- Relevant service.
- Implementation status.
- Test status.

Include references to generated API documentation where available.

#### I. Frontend Implementation Status

Document:

- Implemented screens.
- Implemented routes.
- Reusable components.
- State management.
- API integration status.
- Responsive design status.
- Accessibility considerations.
- Language support.
- Voice widget behaviour.
- Known UI issues.

#### J. Wispr Flow and External Dependencies

Document:

- The actual supported integration approach.
- Verified platform capabilities.
- Documentation references.
- Whether direct activation is supported.
- Whether integration has been tested with real dictation.
- Fallback behaviour.
- Required configuration.
- Known external dependency limitations.
- Simulated integrations.
- Optional external AI services.

Never describe an untested integration as working.

#### K. Configuration and Environment

Document:

- Supported environment variable names.
- Default configuration behaviour.
- Local development commands.
- Docker startup commands.
- Port mappings.
- Required software.
- Database initialisation.
- Test commands.
- Troubleshooting commands.

Never record actual API keys, passwords, tokens or secrets.

#### L. Completed Tasks

List completed tasks using their stable task IDs.

For every completed task, include:

- What was implemented.
- Important files created or modified.
- Relevant architectural changes.
- Tests executed.
- Actual verification results.
- Completion date where available.

#### M. Work in Progress

Document the exact current task:

- Task ID.
- Objective.
- Current implementation approach.
- Files already modified.
- Functions or components partially implemented.
- Remaining work.
- Current errors.
- Expected next action.
- Relevant acceptance criteria.

If development is interrupted midway through a function, component or migration, record that interruption explicitly.

#### N. Pending Tasks

Maintain a prioritised backlog containing:

- Task ID.
- Task description.
- Priority.
- Dependencies.
- Expected output.
- Relevant files.
- Completion criteria.

Clearly identify the next recommended task.

#### O. Known Bugs and Blockers

For every known issue, document:

- Issue ID.
- Description.
- Severity.
- Affected feature.
- Relevant files.
- Error message or sanitised stack trace.
- Steps to reproduce.
- Attempted solutions.
- Current hypothesis.
- Recommended next investigation.
- Whether the issue blocks submission.

Do not conceal unresolved issues.

#### P. Testing and Verification

Document:

- Test commands executed.
- Unit test results.
- Integration test results.
- End-to-end test results.
- Docker startup verification.
- Database persistence verification.
- Voice integration verification.
- Security tests.
- Failed tests.
- Tests not yet executed.
- Manual verification results.

Use explicit statuses:

- PASS
- FAIL
- NOT_RUN
- BLOCKED

Record evidence or reference the relevant test report.

Never fabricate successful execution.

#### Q. Architectural Decisions

Document important decisions and their reasons.

Examples:

- Why SQLite was selected instead of PostgreSQL for Round 2.
- Why an Android-first PWA was selected instead of a native-only APK.
- Why financial calculations use integer paise.
- Why external AI is optional.
- Why bank SMS reconciliation uses simulated evidence in the web prototype.

For significant decisions, record:

- Decision ID.
- Context.
- Alternatives considered.
- Selected approach.
- Reason.
- Trade-offs.
- Impact on future development.

#### R. Latest Changes

Summarise recent changes, including:

- Files created.
- Files modified.
- Files removed.
- Database changes.
- Dependency changes.
- API changes.
- UI changes.
- Bug fixes.
- Behaviour changes.

Reference `CHANGELOG.md` for historical details.

#### S. Exact Next Steps

This section is mandatory.

Provide clear instructions for the next development agent.

Include:

1. The first file or module to inspect.
2. The current unfinished task.
3. Commands required to reproduce the current environment.
4. The exact next implementation action.
5. Tests to execute afterwards.
6. Expected successful behaviour.
7. The next dependent task.

Avoid vague statements such as “continue developing the backend.”

Provide actionable instructions with file paths, function names and task IDs.

#### T. Handover Summary

End the document with a concise but complete handover summary explaining:

- What currently works.
- What does not work.
- What is partially implemented.
- What has been tested.
- What remains untested.
- Current blockers.
- What must be implemented next.
- Which architectural constraints must not be violated.

An incoming agent should be able to understand the current development position by reading this file without consulting previous conversations.

### 3.4 AGENTS.md — Permanent Development Agent Instructions

Create an `AGENTS.md` file containing permanent instructions applicable to every development agent working on LedgR.

Every incoming agent must follow this startup protocol:

1. Read `AGENTS.md`.
2. Read `PROJECT_STATE.md`.
3. Read `IMPLEMENTATION_PLAN.md`.
4. Read the latest entries in `CHANGELOG.md`.
5. Read relevant architecture and testing documentation.
6. Inspect the actual repository structure.
7. Inspect Git status and recent commits when available.
8. Identify the current unfinished task.
9. Verify documented information against the actual code.
10. Continue development from the current state.

Every agent must:

- Preserve existing working functionality.
- Avoid recreating already implemented modules.
- Avoid unnecessary project-wide rewrites.
- Follow the established technology stack.
- Respect database and API contracts.
- Maintain existing naming conventions.
- Preserve financial integrity rules.
- Maintain backward compatibility where feasible.
- Avoid deleting files without understanding their purpose.
- Avoid overwriting another developer's uncommitted work.
- Verify new changes against existing tests.
- Update documentation after meaningful changes.
- Document significant architectural deviations before proceeding.
- Never expose secrets or sensitive information.
- Never fabricate implementation progress.

If documentation conflicts with actual code, investigate the discrepancy and correct the documentation.

The repository's verified implementation is authoritative for actual behaviour. The implementation plan is authoritative for intended scope and priorities.

### 3.5 CHANGELOG.md — Development History

Maintain a chronological record of significant changes.

Each entry should include:

- Date or session identifier.
- Task ID.
- Features added.
- Files modified.
- Bugs fixed.
- Database or API changes.
- Dependencies added or removed.
- Breaking changes.
- Tests executed.
- Known issues introduced.
- Follow-up work.

Do not duplicate the entire source code or every insignificant change.

Maintain concise but meaningful development history.

### 3.6 Mandatory State Update Protocol

Update `PROJECT_STATE.md` and `IMPLEMENTATION_PLAN.md`:

- Before starting a major implementation task.
- After completing every meaningful task.
- After changing the database schema.
- After modifying API contracts.
- After introducing or removing dependencies.
- After changing architecture.
- After completing a development phase.
- After executing significant tests.
- When encountering a blocker.
- Before switching to another task.
- Before ending a development session.
- Before handing over to another agent.
- Before approaching a context-window limit, where possible.

Update `CHANGELOG.md` after significant completed changes.

Do not wait until the entire application is complete to document progress.

### 3.7 Agent Handover and Context Recovery

If an agent is replaced, the session resets or the context window becomes insufficient:

- Preserve the existing repository.
- Do not restart implementation from scratch.
- Read the persistent project documentation.
- Inspect current files and uncommitted changes.
- Reconcile the documented state with the actual implementation.
- Resume the current task using the recorded next steps.
- Execute relevant verification tests.
- Update the project-state file.
- Continue with the next eligible task.

If the current task cannot be completed, document the partial implementation and blockers before moving to an independent task.

### 3.8 Definition of Done

A development task is considered complete only when:

- Required code has been implemented.
- Relevant components have been connected.
- Acceptance criteria have been satisfied.
- Financial and security requirements have been respected.
- Relevant tests have been executed successfully.
- Known limitations have been documented.
- `IMPLEMENTATION_PLAN.md` has been updated.
- `PROJECT_STATE.md` has been updated.
- `CHANGELOG.md` has been updated when applicable.

If a task cannot be tested, mark it as IMPLEMENTED_UNTESTED rather than fully complete.

Keep documentation accurate, maintainable and free of confidential information.

---

## 4. Target Users

Design LedgR primarily for:

- Kirana and general store owners.
- Hardware merchants.
- Repair and service centres.
- Small wholesalers.
- Home-based businesses.
- Other micro-business owners across urban, semi-urban and rural India.

Accommodate users with:

- Limited digital and accounting literacy.
- Budget Android smartphones.
- Unstable internet connections.
- Regional accents.
- Telugu, Hindi and English language preferences.
- Natural code-switched conversations.
- Limited time during busy business hours.

Users should not need to understand traditional accounting terminology or manually complete complex transaction forms.

---

## 5. Technology Stack

Use a feasible, affordable and modular architecture suitable for a short hackathon development cycle.

### Frontend

- React with Vite.
- TypeScript.
- Tailwind CSS.
- Lucide React icons.
- Recharts for interactive financial visualisations.
- React Router for navigation.
- Progressive Web Application capabilities.
- IndexedDB for offline drafts and synchronisation queues.

### Android Compatibility

- Android-first responsive web application.
- Installable Progressive Web App.
- Capacitor-compatible architecture for future native Android packaging.
- Native Android bridges only when necessary and feasible.
- Support desktop browsers for hackathon evaluation.

The primary deliverable must be a Docker-compatible web application with an Android-first user experience.

Do not make Docker startup dependent on Android Studio, an emulator or native APK installation.

### Backend

- Python FastAPI.
- Pydantic for schema validation.
- SQLAlchemy for database operations.
- Alembic for database migrations where appropriate.
- REST APIs.
- Modular service-based architecture.

### Database

- SQLite for the Round 2 prototype.
- Persistent Docker volume.
- PostgreSQL-compatible data models for future cloud deployment.
- Atomic database transactions.
- Foreign keys and database-level integrity constraints.

### Intelligence Layer

- Local deterministic multilingual transaction parser.
- Intent classification.
- Entity extraction.
- Contextual conversation state.
- Persistent shop vocabulary.
- Rule-based financial validation.
- Optional external LLM adapter for advanced language interpretation.

External AI must enhance the application rather than become a mandatory dependency.

### Voice Layer

- Wispr Flow as the primary online dictation interface.
- Supported operating-system dictation and focused text input.
- Platform-supported text-to-speech.
- Independent offline speech recognition adapter where supported.
- Manual input as an emergency recovery mechanism.

### Infrastructure

- Docker.
- Docker Compose.
- GitHub.
- Optional HTTPS cloud deployment.

Document why each technology was selected and its scalability, affordability and operational limitations.

Verify dependency compatibility and maintain reproducible dependency versions.

---

## 6. Application Architecture

Organise the application into independent modules.

```text
User Interface
       ↓
Wispr Flow Dictation Interface
       ↓
Transcript Processing
       ↓
Intent Classification
       ↓
Entity Extraction
       ↓
Contextual Intelligence & Shop Memory
       ↓
Deterministic Financial Validation
       ↓
Merchant Confirmation
       ↓
Accounting Engine
       ↓
Persistent Database
       ↓
Dashboards, Reports & Voice Responses
```

Separate voice recognition, financial processing, data persistence and visual presentation.

An AI model must never directly modify financial records.

Every financial mutation must pass through deterministic validation, explicit merchant approval and the accounting service.

Maintain current architectural documentation in `docs/ARCHITECTURE.md` and reference it from `PROJECT_STATE.md`.

---

## 7. Authentication and Business Onboarding

Implement lightweight but functional authentication.

Provide:

- Business registration.
- Merchant login and logout.
- Business name.
- Merchant name.
- Business category.
- Preferred language.
- Optional contact information.
- Secure password hashing.
- Authenticated API access.
- Business-level data isolation.

Include a clearly labelled demo workspace so hackathon judges can explore the application immediately without registration.

Isolate demo records from actual merchant records.

Never use hardcoded production credentials.

---

## 8. Wispr Flow Integration — Primary Voice Interface

Wispr Flow must be the primary online speech-to-text interaction mechanism throughout LedgR.

Use its officially supported dictation capabilities to insert transcribed speech into LedgR's focused input field.

Before implementing the integration, verify the officially documented capabilities, supported platforms and availability of Wispr Flow.

Do not invent:

- Wispr Flow REST APIs.
- SDKs that do not exist.
- Unofficial activation endpoints.
- Undocumented microphone controls.
- Unsupported Android integrations.
- Artificial transcription confidence scores.

If direct programmatic activation is unavailable, focus the LedgR input field and guide the merchant to activate Wispr Flow through its supported keyboard, shortcut or operating-system interface.

Provide a functioning dictation workflow on a supported environment for the hackathon demonstration.

Do not silently replace Wispr Flow with another speech provider while claiming Wispr Flow integration.

Use Wispr Flow for:

- Recording sales.
- Recording expenses.
- Customer credit transactions.
- Credit repayments.
- Contextual corrections.
- Transaction confirmations.
- Inventory updates.
- Financial queries.
- Business assistant conversations.
- Payment reminder requests.

Generate spoken responses separately using text-to-speech.

Use independent on-device speech recognition strictly as an emergency fallback when supported.

If Wispr Flow is unavailable, provide an explicit status message and a manual recovery option.

The application must still launch without Wispr Flow installed.

Document the verified integration mechanism, tested platforms and actual limitations in `PROJECT_STATE.md` and `docs/DEPENDENCIES.md`.

---

## 9. Floating Voice Copilot

Create a movable, semi-transparent, expandable floating voice widget accessible from every main application screen.

The widget should:

- Remain visible without obstructing important content.
- Support dragging and repositioning.
- Include a microphone or dictation activation control.
- Expand during conversations.
- Collapse after successful transactions.
- Preserve unfinished conversation drafts.
- Display the recognised transcript.
- Display extracted financial details.
- Support corrections, confirmations and cancellation.
- Remember its last position.

Display the following interaction states where applicable:

1. Ready.
2. Awaiting dictation.
3. Transcript received.
4. Processing.
5. Clarification required.
6. Awaiting confirmation.
7. Saving.
8. Successfully saved.
9. Offline or unavailable.
10. Error recovery.

Only show a listening state when actual recording status is available. Do not falsely indicate microphone activity.

Avoid continuous microphone recording.

For the Round 2 web prototype, implement the widget inside the application.

Native system-wide Android overlays may be added during the finale.

---

## 10. Mandatory End-to-End Voice Workflow

Implement the following as the flagship demonstration.

### Step 1 — Merchant speaks

The merchant opens the floating voice widget and dictates:

“రమేష్ అన్న, bill ₹500, ₹200 cash, ₹200 UPI, మిగతాది ఉధార్.”

### Step 2 — Speech transcription

Wispr Flow inserts the transcript into the focused LedgR input field.

### Step 3 — Contextual interpretation

The intelligence engine identifies:

- Intent: Record sale.
- Customer: Ramesh.
- Total amount: ₹500.
- Cash payment: ₹200.
- UPI payment: ₹200.
- Outstanding credit: ₹100.
- Currency: INR.

### Step 4 — Financial validation

Validate:

```text
Total sale = Cash + UPI + Credit

₹500 = ₹200 + ₹200 + ₹100
```

Calculate all monetary values in integer paise.

Do not use floating-point arithmetic for financial records.

### Step 5 — Payment reconciliation

Check whether relevant bank SMS evidence is available for the UPI payment.

If matching evidence is unavailable, label the UPI payment as pending verification.

Never falsely claim that a UPI payment has been independently verified.

### Step 6 — Visual confirmation

Display an interactive transaction preview:

| Field | Value |
|---|---|
| Customer | Ramesh |
| Total bill | ₹500 |
| Cash | ₹200 |
| UPI | ₹200 |
| Outstanding credit | ₹100 |

Use:

- Green indicators for financially validated fields.
- Amber indicators for uncertain or unresolved fields.
- Red indicators for invalid values.

These colours must not be the only way of communicating status.

### Step 7 — Spoken confirmation

Use text-to-speech to respond:

“రమేష్ account లో ₹100 ఉధార్ add చేయాలా?”

### Step 8 — Merchant approval or correction

Accept voice confirmations such as:

- “సరే.”
- “Confirm.”
- “Save చెయ్యి.”
- “हाँ, सेव करो.”

Accept contextual corrections such as:

- “Cash ₹300 కాదు, ₹200.”
- “UPI ₹100.”
- “Customer Ramesh mechanic.”
- “Total ₹600.”

Preserve the existing conversation context.

Recalculate the transaction after every correction and request confirmation again.

Bind confirmation to the latest validated draft version. Any subsequent change must invalidate the previous approval.

### Step 9 — Atomic transaction storage

Only after explicit approval:

- Save the transaction.
- Create separate payment records.
- Update the customer ledger.
- Record outstanding credit.
- Update applicable inventory when products and quantities are explicitly identified.
- Generate an audit record.
- Prevent duplicate transaction creation.
- Update dashboards dynamically.

### Step 10 — Completion

Respond verbally:

“Transaction save అయింది.”

Display a transaction receipt and collapse the floating widget.

Only report successful storage after receiving confirmation that the database transaction has committed.

This complete workflow is mandatory for Round 2.

---

## 11. Multilingual Contextual Intelligence

Create an intelligence engine that supports natural Telugu, Hindi, English and mixed-language commands.

Do not rely entirely on rigid command syntax.

Implement:

- Intent classification.
- Named entity extraction.
- Currency recognition.
- Number normalisation.
- Customer matching.
- Product matching.
- Regional vocabulary.
- Payment method identification.
- Contextual correction handling.
- Conversation state management.
- Clarification requests.
- Financial consistency checks.

Support intents including:

- Record sale.
- Record expense.
- Record credit sale.
- Record split-payment transaction.
- Record repayment.
- Add inventory.
- Sell inventory.
- Check outstanding balance.
- Check sales.
- Check expenses.
- Check cash flow.
- Check inventory.
- Reverse transaction.
- Generate payment reminder.
- General business query.
- Price inquiry.
- Bargaining.
- Cancellation.
- Confirmation.

Distinguish actual business transactions from statements such as:

- “Sugar price ఎంత?”
- “₹100 కి ఇస్తారా?”
- “Can you reduce the price?”
- “రమేష్ ఎంత ఇవ్వాలి?”

These must not automatically create transactions.

Use a conversation state machine with explicit draft, clarification, confirmation, cancellation and committed states.

Unsupported or ambiguous statements should result in a clarification request rather than an invented interpretation.

---

## 12. Persistent Shop Memory

Implement business-specific vocabulary and contextual memory.

Store:

- Customer names.
- Confirmed nicknames.
- Customer aliases.
- Product names.
- Product aliases.
- Known selling prices.
- Purchase prices.
- Regional units.
- Preferred language.
- Previously confirmed entity mappings.

Examples:

- Ramesh anna → confirmed customer Ramesh.
- పావు కిలో → 250 grams.
- అర కిలో → 500 grams.
- డేఢ్ కిలో → 1.5 kilograms.
- సవా కిలో → 1.25 kilograms.

Never permanently learn an uncertain mapping without merchant confirmation.

When multiple customers match a name, ask:

“రమేష్ mechanic ఆ లేక రమేష్ teacher ఆ?”

Historical product prices may be suggested but must not be silently assumed when the current price is uncertain.

Maintain shop memory separately for each business.

---

## 13. Deterministic Accounting Engine

Implement an independent financial accounting engine.

Support:

- Cash sales.
- UPI sales.
- Credit sales.
- Split-payment sales.
- Expenses.
- Customer repayments.
- Partial repayments.
- Transaction reversals.
- Inventory-related sales and purchases.

Maintain separate financial concepts:

- Sales revenue.
- Cash collected.
- UPI payments recorded.
- UPI payments pending verification.
- Outstanding receivables.
- Expenses.
- Cash flow.
- Inventory purchases.
- Customer repayments.

### Mandatory accounting rules

- Store every monetary amount in integer paise.
- Use atomic database transactions.
- Prevent negative or invalid payment amounts.
- Validate payment breakdowns.
- Prevent duplicate financial mutations.
- Use idempotency keys.
- Maintain immutable accounting entries.
- Reverse incorrect transactions rather than permanently deleting financial history.
- Maintain timestamps and audit records.
- Prevent repayments from silently creating negative outstanding balances.
- Clearly distinguish customer advances if supported.
- Do not count credit repayments as new sales revenue.
- Do not count uncollected credit as cash received.
- Do not treat unverified UPI payments as independently verified funds.
- Do not calculate profit from revenue alone.
- Display profit only when sufficient cost information is available.

Example:

A merchant makes a ₹500 sale with ₹200 cash, ₹200 UPI and ₹100 credit.

Record:

- Revenue: ₹500.
- Cash collected: ₹200.
- UPI recorded: ₹200.
- Outstanding receivable: ₹100.

If the customer later repays ₹50 in cash:

- Revenue remains ₹500.
- Total cash collected becomes ₹250.
- Outstanding receivable becomes ₹50.

Generate balanced ledger postings for financial transactions.

Perform server-side validation immediately before committing each financial operation.

Validate all financial calculations through automated tests.

Document the ledger model, posting rules and financial invariants in `docs/ACCOUNTING.md`.

---

## 14. Database Design

Maintain separate relational records for:

- Users.
- Businesses.
- Customers.
- Customer aliases.
- Products.
- Product aliases.
- Transactions.
- Transaction items.
- Payments.
- Ledger entries.
- Inventory movements.
- SMS reconciliation evidence.
- Payment matches.
- Voice conversation drafts.
- Shop vocabulary.
- Audit logs.
- Synchronisation queue.

Include appropriate:

- Primary keys.
- Foreign keys.
- Unique constraints.
- Indexes.
- Business identifiers.
- Creation timestamps.
- Transaction status.
- Verification status.
- Idempotency identifiers.

Derive customer outstanding balances from valid ledger records rather than relying exclusively on manually updated balance fields.

Ensure data remains available after browser refreshes, application restarts and Docker container restarts.

Use explicit database migrations for schema changes where appropriate.

Never delete existing data simply to resolve migration or compatibility errors.

Record all schema changes and migration status in `PROJECT_STATE.md`.

---

## 15. UPI and Bank SMS Reconciliation

Implement a payment reconciliation module supporting:

- Payment amount.
- Transaction timestamp.
- Bank reference number.
- UPI transaction reference.
- Payment status.
- Duplicate prevention.

Match payment records against available bank credit SMS evidence.

Potential matches should consider:

- Exact monetary amount.
- Configurable time window.
- Unique transaction reference.
- Previously matched messages.
- Incoming credit versus outgoing debit.

Payment statuses:

- Recorded.
- Pending verification.
- Evidence matched.
- Ambiguous match.
- Mismatch.
- Reversed.

SMS evidence alone must not be described as definitive bank settlement verification.

Never read unrelated personal messages.

Never request OTPs, UPI PINs or banking credentials.

### Round 2 fallback

If Android SMS permissions or native capabilities are unavailable:

- Implement a clearly labelled simulated SMS inbox.
- Allow authorised users to add sample bank credit messages.
- Parse the messages using the actual reconciliation engine.
- Match them against real stored transaction records.
- Demonstrate duplicate prevention and mismatch handling.

The sample messages may be simulated, but the matching logic must be functional.

Clearly distinguish simulated evidence from actual bank evidence.

---

## 16. Additional Voice Commands

Implement the following commands using the same intelligence and confirmation workflow.

### Customer repayment

“రమేష్ old balance లో ₹300 ఇచ్చాడు.”

Identify the customer, repayment amount and payment method. Request clarification if necessary and update outstanding balances after approval.

### Sales query

“Today sales ఎంత?”

Retrieve actual recorded sales for the selected date and display and speak the result.

### Outstanding credit

“ఎవరెవరి ఉధార్ pending ఉంది?”

Display customers with outstanding balances.

### Inventory sale

“పావు కిలో sugar అమ్మాను.”

Interpret 250 grams, match the product, determine whether price information is sufficient and update stock only after confirmation.

### Expenses

“Shop rent ₹5,000 cash ఇచ్చాను.”

Record the expense category, amount and payment method.

### Transaction reversal

“Last transaction cancel చెయ్యి.”

Identify the eligible transaction, display its financial impact, request explicit approval and create an auditable reversal.

### Payment reminders

“సురేష్‌కి payment reminder పంపు.”

Generate a WhatsApp payment reminder containing the correct outstanding amount.

Display the message for merchant approval.

Open a supported WhatsApp sharing interface instead of falsely claiming the message has been automatically delivered.

---

## 17. Conversational Business Assistant

Create a dedicated conversational assistant accessible through the floating voice widget and a full-screen interface.

Support queries such as:

- Today sales ఎంత?
- This week expenses ఎంత?
- Who has the highest pending credit?
- How much cash did I collect today?
- Which products are low in stock?
- Show Ramesh's transaction history.
- How much udhaar is pending?
- Compare this week with last week.
- What are my top-selling products?

The assistant must retrieve figures from stored records.

Never hallucinate business metrics.

Use predefined query handlers for zero-key functionality.

Optional external AI may interpret complex queries but must retrieve actual financial information from authorised application services.

Respond using:

- Spoken answers.
- Short text explanations.
- Relevant transaction cards.
- Interactive charts.
- Customer or product drill-downs.

Separate informational queries from commands that modify financial data.

---

## 18. Application Screens

Build the following functional screens.

### 1. Welcome and Onboarding

- LedgR branding.
- Business registration.
- Login.
- Language selection.
- Demo workspace entry.

### 2. Business Dashboard

Display:

- Today's sales.
- Cash collected.
- UPI payments.
- Outstanding credit.
- Expenses.
- Cash flow.
- Pending payment verification.
- Recent transactions.
- Low-stock alerts.
- Revenue trends.

### 3. Transactions

Include:

- Transaction history.
- Search.
- Date filters.
- Payment method filters.
- Transaction details.
- Verification status.
- Reversal functionality.
- Voice-based transaction creation.

### 4. Customers and Udhaar

Include:

- Customer profiles.
- Outstanding balances.
- Credit history.
- Repayment history.
- Customer aliases.
- Payment reminders.
- Customer-level drill-downs.

### 5. Inventory

Include:

- Product catalogue.
- Available stock.
- Selling price.
- Purchase price.
- Regional units.
- Stock movement history.
- Low-stock thresholds.
- Voice-based stock updates.

### 6. Payment Reconciliation

Include:

- Recorded UPI payments.
- Pending verification.
- Matched evidence.
- Duplicate evidence warnings.
- Simulated SMS inbox where required.

### 7. Business Assistant

Include:

- Conversational interface.
- Voice input.
- Spoken responses.
- Contextual suggestions.
- Database-driven financial insights.

### 8. Settings

Include:

- Business profile.
- Language preferences.
- Voice configuration.
- Text-to-speech preferences.
- Data export.
- Privacy settings.
- Sync status.
- Demo environment information.

Prioritise fully functional screens over adding incomplete modules.

---

## 19. UI/UX Design System

Create a modern, trustworthy and professional FinTech interface.

### Visual identity

- Brand: LedgR.
- Tagline: Your Shop. Your Voice. Your Ledger.
- Primary colour: Deep navy or indigo.
- Secondary colour: Teal or emerald.
- Neutral backgrounds.
- High-contrast typography.
- Minimal shadows.
- Consistent iconography.
- Clean, accessible financial cards.

### Android-first experience

- Large touch targets.
- Responsive layouts.
- Bottom navigation.
- Floating voice widget.
- Readable multilingual typography.
- Minimal typing.
- Accessible colour contrast.
- Clear transaction confirmation screens.
- Simple business terminology.

Suggested mobile navigation:

```text
Home | Transactions | Customers | Inventory | More
```

Use an expandable sidebar on desktop.

Use suitable fonts for Telugu and Hindi text, with reliable fallback fonts.

Support Telugu, Hindi and English labels for the primary workflows.

Avoid:

- Excessive gradients.
- Unnecessary animations.
- Cluttered dashboards.
- Tiny text.
- Decorative charts without useful data.
- Non-functional buttons.
- Fake loading animations.

Optimise for budget smartphones and slower internet connections.

Maintain reusable design tokens and components rather than introducing inconsistent styling across screens.

---

## 20. Interactive Dashboards

Calculate all dashboard figures dynamically from stored records.

Include:

- Revenue trend line chart.
- Sales by payment method.
- Expenses by category.
- Cash flow comparison.
- Outstanding credit distribution.
- Customer-wise receivables.
- Inventory movement trends.
- Top-selling products.
- Low-stock alerts.

Provide filters for:

- Today.
- Yesterday.
- Last seven days.
- This month.
- Custom date range.

Support interactive drill-downs into underlying records.

Charts must update automatically after confirmed financial transactions.

Do not use hardcoded financial statistics outside an explicitly labelled demo dataset.

Handle empty datasets with useful empty states.

Use consistent metric definitions and the merchant's configured business timezone.

Ensure reversals and repayments are reflected correctly in all reports.

---

## 21. Offline Functionality and Synchronisation

Implement offline resilience without falsely claiming unsupported capabilities.

Round 2 requirements:

- Persistent local transaction drafts.
- Cached application interface where feasible.
- IndexedDB-based offline queue.
- Stable identifiers for queued operations.
- Retry failed requests.
- Prevent duplicate submissions after reconnection.
- Display pending, saved and failed sync states.
- Preserve conversation drafts during connectivity loss.

Use independent offline speech recognition only when actual on-device support is available.

Otherwise provide manual input and preserve the existing workflow.

Do not claim browser-based speech recognition is offline unless its processing mode has been verified.

For future cloud synchronisation, design:

- Authenticated synchronisation endpoints.
- Secure transport.
- Idempotent operations.
- Conflict detection.
- Retry mechanisms.
- Auditability.
- Business-level data isolation.

Revalidate queued financial operations before committing them to the database.

Distinguish locally queued transactions from successfully committed transactions.

Implement secure synchronisation if feasible within the prototype timeline. Otherwise clearly document it as finale scope.

---

## 22. Error Handling and Recovery

Handle realistic failure scenarios.

### Background noise

- Request repetition when the transcript is unclear.
- Use noise suppression only where supported.
- Never fabricate recognition quality measurements.

### Regional accents

- Match confirmed customer and product vocabulary.
- Request clarification for unfamiliar entities.

### Ambiguous amounts

Ask:

“₹150 అన్నారా లేక ₹1,500 అన్నారా?”

Never guess critical financial amounts.

### Duplicate customers

Display matching customers and request merchant selection.

### Incorrect payment breakdown

Explain the mismatch and request correction.

### UPI mismatch

Preserve pending verification status.

### Recognition failure

Retain the existing draft and allow retry or manual correction.

### Connectivity failure

Preserve local drafts and synchronise safely after connectivity returns.

### Accidental transaction

Provide cancellation before confirmation and auditable reversal after confirmation.

### Duplicate requests

Use idempotency controls to prevent repeated ledger entries.

### External service failure

Show clear availability messages without crashing the application.

### Development errors

When implementation errors occur:

- Identify the root cause.
- Record the issue in `PROJECT_STATE.md`.
- Preserve working functionality.
- Apply the smallest appropriate fix.
- Execute regression tests.
- Update the issue status.

Do not repeatedly attempt previously failed approaches without investigating why they failed.

---

## 23. Security and Privacy

Implement appropriate prototype-level security.

- Hash passwords securely.
- Validate all API inputs.
- Prevent unauthorised business-data access.
- Use parameterised database operations.
- Keep secrets out of source code.
- Restrict production CORS settings.
- Minimise sensitive logging.
- Request microphone and SMS permissions only when necessary.
- Avoid retaining raw audio by default.
- Retain only relevant SMS evidence.
- Never collect OTPs, UPI PINs or banking passwords.
- Require explicit approval before financial mutations.
- Maintain audit trails.
- Support merchant-controlled data export.
- Use HTTPS for external deployment.
- Implement encryption for sensitive stored information where feasible.

Document the actual security controls and remaining limitations.

Do not claim regulatory certification, banking integration or production-grade security unless independently verified.

LedgR is a bookkeeping assistant, not a bank or payment processor.

Ensure public project documentation and test fixtures contain no actual merchant data, credentials or personal banking messages.

---

## 24. Third-Party Dependencies and Risk Management

Implement provider-independent interfaces wherever possible.

| Dependency | Risk | Mitigation |
|---|---|---|
| Wispr Flow | Pricing changes, platform limitations or service outage | Supported dictation interface, explicit availability handling and emergency fallback |
| External LLM | API costs, rate limits or downtime | Deterministic local transaction parser |
| Text-to-speech | Regional-language voice limitations | Platform-supported voices and visual responses |
| Android SMS access | Permission and distribution restrictions | Clearly labelled simulated SMS reconciliation |
| Internet | Unstable connectivity | Local drafts, retries and offline queue |
| Cloud infrastructure | Increased hosting cost | Portable Docker architecture |
| Database | Data loss or corruption | Persistent storage, integrity constraints and documented backups |

External dependencies must not prevent the application from launching.

Document which mitigations are implemented and which are planned.

Record all external service requirements, pricing risks and verified platform limitations in `docs/DEPENDENCIES.md`.

---

## 25. Development Phases

Implement sequentially and verify each phase before proceeding.

Each phase must contain identifiable tasks in `IMPLEMENTATION_PLAN.md`.

### Phase 0 — Analysis, Planning and Project Memory

- Analyse the complete product requirements.
- Inspect the existing repository, if present.
- Verify Wispr Flow integration capabilities.
- Finalise the technology stack.
- Define system architecture.
- Define database and API contracts.
- Establish the P0, P1 and P2 feature scope.
- Create `IMPLEMENTATION_PLAN.md`.
- Create `PROJECT_STATE.md`.
- Create `AGENTS.md`.
- Create `CHANGELOG.md`.
- Establish testing and verification criteria.
- Identify architectural risks and contingency plans.

Acceptance criteria:

The implementation plan is actionable, the initial repository state is documented and an incoming agent can understand the project requirements without prior conversation context.

### Phase 1 — Project Foundation

- Project structure.
- Frontend and backend.
- Authentication.
- Database schema.
- Docker Compose.
- Demo workspace.

Verify zero-key application startup immediately.

### Phase 2 — Accounting Engine

- Sales.
- Split payments.
- Credit.
- Repayments.
- Expenses.
- Reversals.
- Ledger validation.
- Atomic persistence.

### Phase 3 — Wispr Flow Workflow

- Focused dictation input.
- Supported activation workflow.
- Transcript processing.
- Spoken responses.
- Availability handling.

### Phase 4 — Contextual Intelligence

- Multilingual parsing.
- Entity extraction.
- Shop memory.
- Clarifications.
- Corrections.
- Confirmation state machine.

### Phase 5 — Floating Voice Copilot

- Movable widget.
- Interaction states.
- Transaction preview.
- Confirmation interface.
- Context preservation.

### Phase 6 — Payment Reconciliation

- SMS evidence parsing.
- Matching engine.
- Duplicate detection.
- Pending verification.
- Simulated SMS fallback.

### Phase 7 — Business Intelligence

- Database-driven dashboards.
- Customer profiles.
- Transaction history.
- Inventory.
- Conversational queries.

### Phase 8 — Offline Recovery

- Local drafts.
- Retry queue.
- Idempotency.
- Connectivity status.
- Synchronisation where feasible.

### Phase 9 — Testing and Submission

- Unit testing.
- Integration testing.
- End-to-end testing.
- Docker testing.
- Independent installation testing.
- Documentation.
- Demo preparation.
- Submission readiness verification.
- Final project-state update.

At the end of every phase:

1. Execute relevant tests.
2. Verify acceptance criteria.
3. Record actual results.
4. Update `IMPLEMENTATION_PLAN.md`.
5. Update `PROJECT_STATE.md`.
6. Update `CHANGELOG.md`.
7. Record the exact next task.

Do not proceed blindly when foundational functionality is broken.

---

## 26. Round 2 Feature Prioritisation

### P0 — Mandatory

Complete these before implementing optional features:

- Implementation plan and persistent project-state files.
- Docker startup without API keys.
- Working application on port 3000.
- Actual Wispr Flow dictation workflow on a supported environment.
- Multilingual transaction extraction.
- Split-payment transactions.
- Customer credit tracking.
- Contextual corrections.
- Explicit voice confirmation.
- Persistent financial records.
- Accurate accounting calculations.
- Customer repayments.
- Database-driven dashboard.
- Basic in-app floating voice interface.
- README and `.env.example`.
- Core accounting and integration tests.

### P1 — High Priority

Implement after the mandatory workflow is stable:

- Advanced draggable floating voice copilot.
- Customer aliases.
- Inventory tracking.
- Conversational financial queries.
- Auditable reversals.
- Simulated SMS reconciliation.
- Interactive financial charts.
- Offline draft persistence.
- Payment reminder generation.
- Expanded multilingual interface.

### P2 — Finale Scope

Implement only if sufficient time remains:

- Native Android APK.
- System-wide Android overlay.
- Actual Android bank SMS access.
- Advanced offline multilingual ASR.
- Full cloud synchronisation.
- Advanced AI-powered business recommendations.
- Automated supplier management.
- Multi-branch business support.
- Advanced accounting reports.

Never sacrifice P0 reliability for P2 functionality.

Document all deferred functionality and the reasons for deferral.

---

## 27. Testing Requirements

Create automated tests for:

| Test scenario | Expected behaviour |
|---|---|
| ₹500 split-payment sale | Correct cash, UPI and credit allocation |
| Partial customer repayment | Outstanding balance decreases correctly |
| Credit repayment | Sales revenue remains unchanged |
| Contextual amount correction | Draft recalculates before confirmation |
| Stale draft approval | Previous confirmation becomes invalid |
| Duplicate customer names | Clarification requested |
| Duplicate transaction request | No additional ledger entries |
| Duplicate SMS reference | Evidence cannot be reused |
| Payment mismatch | Payment remains pending |
| Regional quantity conversion | Correct inventory units |
| Price inquiry | No financial mutation |
| Bargaining statement | No financial mutation |
| Transaction cancellation | Draft discarded safely |
| Transaction reversal | Compensating ledger entries created |
| Failed database operation | Entire financial operation rolls back |
| Missing API keys | Application launches successfully |
| Missing `.env` file | Application launches successfully |
| Database restart | Financial records remain available |
| Connectivity failure | Unfinished drafts preserved |
| Duplicate offline retry | No duplicate financial records |
| Cross-business access | Unauthorised access rejected |
| Invalid payment breakdown | Transaction rejected before saving |

Test actual Telugu, Hindi, English and mixed-language conversations.

Include examples involving regional accents, ambiguous amounts and noisy environments where real testing is possible.

Record actual test results.

Never mark a test as passed unless it has been executed successfully.

Maintain `docs/TEST_REPORT.md` containing:

- Test ID.
- Related implementation task ID.
- Test description.
- Test environment.
- Test command.
- Expected output.
- Actual output.
- Result.
- Known limitations.
- Related issue IDs.

Keep the summary test status synchronised with `PROJECT_STATE.md`.

---

## 28. Project Repository Structure

Use a clean monorepo structure.

```text
LedgR/
│
├── AGENTS.md
├── IMPLEMENTATION_PLAN.md
├── PROJECT_STATE.md
├── CHANGELOG.md
├── README.md
├── docker-compose.yml
├── .env.example
├── .gitignore
├── LICENSE
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── features/
│   │   │   ├── voice/
│   │   │   ├── transactions/
│   │   │   ├── customers/
│   │   │   ├── inventory/
│   │   │   ├── reconciliation/
│   │   │   └── assistant/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── i18n/
│   │   ├── utils/
│   │   └── App.tsx
│   ├── Dockerfile
│   ├── package.json
│   └── vite.config.ts
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── accounting/
│   │   │   ├── intelligence/
│   │   │   ├── reconciliation/
│   │   │   └── synchronisation/
│   │   ├── security/
│   │   ├── database.py
│   │   ├── config.py
│   │   └── main.py
│   ├── migrations/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── ACCOUNTING.md
│   ├── API_REFERENCE.md
│   ├── DATABASE_SCHEMA.md
│   ├── DEPENDENCIES.md
│   ├── SECURITY.md
│   ├── TEST_REPORT.md
│   ├── DEMO_SCRIPT.md
│   └── ROADMAP.md
│
└── scripts/
    ├── smoke-test
    └── development utilities
```

Adapt this structure when necessary without compromising modularity.

Maintain the actual repository structure in `PROJECT_STATE.md`.

Do not create empty modules merely to match the proposed directory structure.

---

## 29. Docker and Installation Requirements

Provide working Dockerfiles and Docker Compose configuration.

Ensure:

- Frontend exposed on port 3000.
- Backend reachable through the frontend API proxy.
- Database stored in a persistent volume.
- Automatic database initialisation.
- Appropriate service health checks.
- Correct service networking.
- No mandatory external API credentials.
- No mandatory `.env` file.
- No machine-specific absolute paths.

The evaluator must be able to execute:

```bash
git clone <repository-url>
cd LedgR
docker compose up --build
```

Then visit:

```text
http://localhost:3000
```

Use relative API routes where appropriate.

Avoid browser API calls pointing to inaccessible internal Docker service hostnames.

Provide commands for stopping the application and running automated tests.

Test startup from a clean repository clone when feasible.

Verify the exact evaluation command:

```bash
docker compose up
```

Do not require additional manual configuration or database setup.

Create a reproducible smoke test that checks:

- Frontend availability.
- Backend health endpoint.
- Database connectivity.
- Demo workspace availability.
- Core transaction API.
- Persistent data behaviour.

Document executed commands and actual results.

---

## 30. Hackathon Demo Mode

Provide a clearly labelled demo business environment.

Include sample:

- Customers.
- Customer aliases.
- Products.
- Inventory records.
- Historical sales.
- Outstanding credit.
- Bank SMS evidence.

Demo data must be stored in the actual database.

All new transactions must use the actual accounting engine.

Provide a safe, explicitly confirmed reset mechanism restricted to the demo workspace.

Provide example transcripts for evaluating the parser without Wispr Flow installed.

Label such inputs as sample transcript testing, not live voice recognition.

### Recommended demonstration sequence

1. Open LedgR.
2. Activate Wispr Flow through its supported interface.
3. Speak a multilingual split-payment transaction.
4. Display the extracted transaction details.
5. Correct an amount through voice.
6. Confirm the transaction through voice.
7. Show updated customer credit and dashboard.
8. Record a partial repayment.
9. Ask for today's sales through voice.
10. Demonstrate Docker startup without secret keys.

The workflow should be demonstrable within three minutes.

Maintain the exact working demonstration sequence in `docs/DEMO_SCRIPT.md`.

Ensure example balances and transactions are internally consistent.

---

## 31. Market and Launch Context

Design the product around a realistic initial rollout.

### Initial users

Target the first 100 merchants through:

- Local kirana stores.
- Hardware merchants.
- Repair centres.
- Direct merchant onboarding.
- Local business associations.
- Retailer networks.

### Growth strategy

- Validate the Telugu-speaking market first.
- Collect merchant feedback.
- Improve regional vocabulary and transaction accuracy.
- Expand to Hindi and additional Indian languages.
- Partner with merchant associations and local business networks.
- Introduce additional financial and inventory features based on validated demand.

Track impact metrics such as:

- Time required to record a transaction.
- Successful voice transaction completion rate.
- Number of clarification requests.
- Bookkeeping error frequency.
- Outstanding credit visibility.
- Merchant retention.
- Weekly transaction activity.

Use verified external statistics when preparing market claims.

Do not invent survey results or claim adoption that has not occurred.

---

## 32. Final Deliverables

Deliver a working application, not merely an implementation plan.

### Application deliverables

1. Complete frontend source code.
2. Complete backend source code.
3. Functional database schema.
4. Deterministic accounting engine.
5. Working multilingual transaction parser.
6. Wispr Flow dictation workflow.
7. Floating voice copilot.
8. Persistent transaction and customer records.
9. Interactive dashboards.
10. Dockerfiles.
11. Working `docker-compose.yml`.
12. `.env.example`.
13. Automated test suite.
14. Demo workspace.

### Mandatory documentation deliverables

| File | Purpose |
|---|---|
| `README.md` | Project introduction, installation and usage |
| `IMPLEMENTATION_PLAN.md` | Complete development plan and task tracking |
| `PROJECT_STATE.md` | Current project implementation state and agent handover |
| `AGENTS.md` | Permanent instructions for development agents |
| `CHANGELOG.md` | Chronological development history |
| `docs/ARCHITECTURE.md` | Current system architecture |
| `docs/ACCOUNTING.md` | Accounting rules and ledger invariants |
| `docs/API_REFERENCE.md` | Implemented API contracts |
| `docs/DATABASE_SCHEMA.md` | Database schema and relationships |
| `docs/DEPENDENCIES.md` | External dependencies, cost and availability risks |
| `docs/SECURITY.md` | Security controls and limitations |
| `docs/TEST_REPORT.md` | Actual executed test results |
| `docs/DEMO_SCRIPT.md` | Three-minute demonstration script |
| `docs/ROADMAP.md` | Future development and finale scope |

### Hackathon preparation

Prepare the repository for public GitHub submission.

Provide a pitch-deck-ready summary covering:

- Problem and solution.
- Target users.
- Addressable market.
- Technology and external dependencies.
- Dependency costs and availability risks.
- Mitigation strategy.
- Go-to-market plan.

Do not claim that deployment, GitHub publication or testing has occurred unless those operations have actually been completed.

---

## 33. Final Implementation Instructions

Begin by analysing the requirements and inspecting the current workspace.

If starting a new project:

1. Establish the architecture.
2. Create the mandatory planning and project-state files.
3. Define stable implementation task IDs.
4. Establish acceptance criteria.
5. Begin Phase 1 immediately.

If continuing an existing project:

1. Read `AGENTS.md`.
2. Read `PROJECT_STATE.md`.
3. Read `IMPLEMENTATION_PLAN.md`.
4. Review `CHANGELOG.md`.
5. Inspect the actual codebase.
6. Identify the unfinished task.
7. Verify the existing implementation.
8. Resume development without unnecessarily rebuilding completed features.

During development:

- Do not stop after generating a development plan.
- Create complete, functional source files.
- Use reusable components and maintainable code.
- Implement backend functionality alongside frontend screens.
- Connect every primary interface to working application services.
- Do not create non-functional buttons.
- Do not hardcode dashboard results.
- Do not fabricate AI responses, recognition results or payment verification.
- Clearly label simulated external integrations.
- Run available tests and fix discovered errors.
- Verify database persistence.
- Verify clean Docker startup.
- Document anything that could not be implemented or tested.
- Prioritise mandatory functionality if time or environment constraints arise.
- Maintain project documentation continuously.
- Preserve existing working functionality.
- Record all significant decisions and implementation changes.

### Development execution cycle

Follow this cycle for every task:

```text
Read Project State
        ↓
Identify Next Task
        ↓
Inspect Existing Implementation
        ↓
Implement Changes
        ↓
Run Relevant Tests
        ↓
Fix Discovered Issues
        ↓
Verify Acceptance Criteria
        ↓
Update Implementation Plan
        ↓
Update Project State
        ↓
Update Changelog
        ↓
Continue Next Task
```

### Mandatory end-of-session procedure

Before ending any development session, update `PROJECT_STATE.md` with:

- Current development phase.
- Last completed task.
- Current unfinished task.
- Files modified.
- Working features.
- Incomplete features.
- Latest test results.
- Known bugs.
- Current blockers.
- Exact next implementation steps.
- Required commands for the next agent.

Ensure the documentation allows another agent to resume without relying on the current conversation.

Do not assume undocumented session memory will be available later.

### Final acceptance criteria

The prototype is considered successful when a merchant can:

1. Speak a multilingual transaction through Wispr Flow.
2. Review extracted financial details.
3. Make a contextual correction.
4. Explicitly confirm the transaction.
5. Persist the financial records.
6. Observe the updated customer balance.
7. Record a partial repayment.
8. Retrieve business insights from the dashboard.

The same application must launch successfully through Docker Compose without requiring any secret API keys or manual environment configuration.

All financial calculations must be consistent, validated and auditable.

Additionally, an incoming development agent must be able to open the repository, read the project documentation, identify the exact development state, understand existing architectural decisions and continue implementation without restarting the project.

**Build LedgR as a reliable voice-first bookkeeping system, not simply a chatbot attached to a dashboard.**

**Maintain the repository as the persistent source of project knowledge, rather than relying on temporary AI conversation context.**

# LedgR
### Your Shop. Your Voice. Your Ledger.