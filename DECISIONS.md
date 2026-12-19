# Merchant Intelligence Decision Log

**Status: Eight proposals approved by the user.** Approval applies to the proposals summarized below. Detailed source specifications have not yet been synchronized. Owner for final specification transcription: TBD (project assignment required). Approval date: 2026-12-19.

| ID | Topic | Proposal summary | Status |
|---|---|---|---|
| MI-D001 | Transaction/refund semantics | Linked adjustment events; non-negative magnitudes; exact INR decimals; net eligible incoming less linked refund/reversal with event-period attribution | APPROVED |
| MI-D002 | Reporting calendar | Asia/Kolkata; local calendar; half-open instant boundaries; Monday-start weeks; current month-to-date; comparison and 366-day limit | APPROVED |
| MI-D003 | Demo authentication | Demo selection binds server-validated merchant to short-lived session cookie; CSRF and tenant tests | APPROVED |
| MI-D004 | API/JSON | Uniform v1 envelope; decimal strings; shared period/provenance/availability/status contracts; offset pagination and aligned P0 endpoints/tools | APPROVED — exact schemas require transcription |
| MI-D005 | Expense source | Manual merchant-entered only; approved categories; idempotent create/list; defer edit/delete | APPROVED |
| MI-D006 | AI scope | Summary, expense summary/breakdown and comparison only; exclude cash and operating surplus | APPROVED |
| MI-D007 | Dataset | Deterministic two-merchant synthetic fixture, adjustments, periods, expenses, manifest and expected results | APPROVED |
| MI-D008 | Financial claims | Recorded-data terminology only; no P0 operating-surplus, actual-profit or cash-available claims | APPROVED |

## Open decisions

These items were not resolved by approval of MI-D001–MI-D008 and must be assigned before the affected work:

| ID | Open item | Owner | Date | Needed by |
|---|---|---|---|---|
| MI-O001 | Confirm actual frontend/backend/library versions and existing toolchain | TBD | TBD | Milestone 0 |
| MI-O002 | Select database local/demo hosting and whether Docker Compose is used | TBD | TBD | Milestone 0 |
| MI-O003 | Inspect any actual transaction source and approve its field/status/adjustment mapping; synthetic fixtures do not settle source semantics | Data owner TBD | TBD | Milestone 1 real-data path |
| MI-O004 | Approve expense category taxonomy, including whether Other is present | Product owner TBD | TBD | Milestone 1/2 |
| MI-O005 | Set demo cookie signing/session secret provisioning, expiry, CSRF mechanism, allowed origins and hosted HTTPS policy | Security/engineering owner TBD | TBD | Milestone 0/4 |
| MI-O006 | Finalize exact API/JSON field schemas, HTTP status mapping, idempotency transport/key retention and expense date representation while transcribing approved contract proposal | API owner TBD | TBD | Milestone 0 |
| MI-O007 | Select exact Ollama version/model, target hardware, timeout/context limits, fallback and measurable quality/latency release gates | AI owner TBD | TBD | Milestone 8 |
| MI-O008 | Decide conversation persistence and retention (default plan: no persistence in P0) | Product/privacy owner TBD | TBD | Milestone 8/9 |
| MI-O009 | Set evaluation set owner, human review owner, pass thresholds and privacy/log retention policy | QA/privacy owner TBD | TBD | Milestone 8/9 |
| MI-O010 | Select transaction detail inclusion in P0; default plan: omit unless it serves an approved journey | Product owner TBD | TBD | Milestone 4/6 |
| MI-O011 | Confirm request/page/result size limits and rate/time limits against expected demo load | Engineering owner TBD | TBD | Milestone 0/4 |

## Temporary assumptions

None are authorized. Roadmap proposals are planning guidance. Any temporary implementation assumption requires a named approver, scope, expiry/revisit condition and explicit entry here.

## Approved decision follow-through

The approved decisions are recorded in PRE_IMPLEMENTATION_DECISIONS.md. Before feature implementation, assign owners and update the relevant original specs in a coordinated change; then record the specification revision/review evidence here. Approval does not itself mean specifications have been updated or implementation is complete.

## Approval record

Approval record: user approved all eight proposals in the conversation. See PRE_IMPLEMENTATION_DECISIONS.md for rationale, alternatives, risks, affected specifications and examples. Original specifications remain unchanged and must be reconciled before implementing the affected contracts.
