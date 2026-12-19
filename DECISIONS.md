# Merchant Intelligence Decision Log

**Status: Eight proposals approved by the user.** The approval applies to the decisions summarized below. Detailed source specifications have not yet been synchronized.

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

## Approval record

Approval record: user approved all eight proposals in the conversation. See PRE_IMPLEMENTATION_DECISIONS.md for rationale, alternatives, risks, affected specifications and examples. Original specifications remain unchanged and must be reconciled before implementing the affected contracts.
