# Merchant Intelligence Decision Log

**Status: Eight original proposals plus MI-D009 and MI-D010 approved by the user.** Approval date: 2026-12-19. MI-D010 contract transcription is recorded below and in MI-API-013/MI-JSON-012.

| ID | Topic | Proposal summary | Status |
|---|---|---|---|
| MI-D001 | Transaction/refund semantics | Linked adjustment events; non-negative magnitudes; exact INR decimals; net eligible incoming less linked refund/reversal with event-period attribution | APPROVED |
| MI-D002 | Reporting calendar | Asia/Kolkata; local calendar; half-open instant boundaries; Monday-start weeks; current month-to-date; comparison and 366-day limit | APPROVED |
| MI-D003 | Demo authentication | Demo selection binds server-validated merchant to short-lived session cookie; CSRF and tenant tests | APPROVED |
| MI-D004 | API/JSON | Uniform v1 envelope; decimal strings; shared period/provenance/availability/status contracts; offset pagination and aligned P0 endpoints/tools | APPROVED; P0 schema transcribed under MI-D010 |
| MI-D005 | Expense source | Manual merchant-entered only; approved categories; idempotent create/list; defer edit/delete | APPROVED |
| MI-D006 | AI scope | Summary, expense summary/breakdown and comparison only; exclude cash and operating surplus | APPROVED |
| MI-D007 | Dataset | Deterministic two-merchant synthetic fixture, adjustments, periods, expenses, manifest and expected results | APPROVED |
| MI-D008 | Financial claims | Recorded-data terminology only; no P0 operating-surplus, actual-profit or cash-available claims | APPROVED |
| MI-D009 | Analytics event normalization | Canonical types INCOMING/REFUND/REVERSAL; success-only event treatment, event-date adjustments, partial data flags, duplicate source-ID safeguards, trusted merchant context, Decimal comparisons | APPROVED |
| MI-D010 | P0 REST contract and demo session | 30-minute signed HttpOnly cookie bound to a server-validated demo merchant; CSRF on writes; allowlisted origins; common v0.1 envelope; 422/401/404/409/503/500 mapping; bounded offset pagination; decimal-string INR; expense-date and Idempotency-Key rules | APPROVED 2026-12-19 |

## Open decisions

These items were not resolved by approval of MI-D001–MI-D008 and must be assigned before the affected work:

| ID | Open item | Owner | Date | Needed by |
|---|---|---|---|---|
| MI-O001 | Confirm actual frontend/backend/library versions and existing toolchain | TBD | TBD | Milestone 0 |
| MI-O002 | Select database local/demo hosting and whether Docker Compose is used | TBD | TBD | Milestone 0 |
| MI-O003 | Inspect any actual transaction source and approve its field/status/adjustment mapping; synthetic fixtures do not settle source semantics | Data owner TBD | TBD | Milestone 1 real-data path |
| MI-O004 | Approve expense category taxonomy, including whether Other is present | Product owner TBD | TBD | Milestone 1/2 |
| MI-O007 | Select exact Ollama model for reliable merchant Q&A, target hardware, timeout/context limits, fallback and measurable quality/latency release gates | AI owner TBD | TBD | Milestone 8/9 |
| MI-O008 | Decide conversation persistence and retention (default plan: no persistence in P0) | Product/privacy owner TBD | TBD | Milestone 8/9 |
| MI-O009 | Set evaluation set owner, human review owner, pass thresholds and privacy/log retention policy | QA/privacy owner TBD | TBD | Milestone 8/9 |

### MI-D011 — Initial local Ollama connectivity and assistant boundary (implemented; evaluation pending)

- Verified on 2026-12-20: local Ollama HTTP service at `http://127.0.0.1:11434`, version `0.40.22`; installed `deepseek-coder:6.7b` (3,827,834,503 reported bytes). A constrained JSON generation probe succeeded once. Cold request was 28.6 seconds, including about 9.3 seconds load and 16.2 seconds generation. Hardware inventory was unavailable due to Windows access denial; native tool calling was not verified.
- Backend adapter configuration uses `MI_OLLAMA_HOST`, `MI_OLLAMA_MODEL`, and `MI_OLLAMA_TIMEOUT_SECONDS`. Ollama is called by backend code only. Output is constrained and validated; timeout, unavailable, model, and invalid-output failures are translated safely. Logs omit prompt and output text.
- Initial application flow adds authenticated `POST /api/v1/assistant/ask`. Backend uses trusted merchant context for recorded collection/expense summaries, then gives aggregate context and question to Ollama for a bounded response. No SQL or model-invoked tool execution is exposed.
- Browser UI provides text Q&A, SpeechRecognition dictation where supported, and SpeechSynthesis playback. Audio stays browser-local; recognized text is sent to the backend.
- This does not select the installed coding model as a quality-approved assistant model. Current route intent handling is keyword-based, only covers summary questions, and has no tool registry, category/comparison dispatch, custom periods, or chat persistence. Keep MI-O007 open pending repeated quality, hardware, and latency evaluation; MI-O009 remains open for evaluation ownership and thresholds.
- Adapter unit evidence: 6 tests passed; focused Ruff check and `git diff --check` passed. No frontend build or end-to-end Q&A check was run.

## Temporary assumptions

None are authorized. The session and API choices recorded below are approved contract decisions, not temporary assumptions.

## Approved decision follow-through

The approved decisions are recorded in PRE_IMPLEMENTATION_DECISIONS.md. MI-O005 and MI-O006 are resolved by MI-D010. MI-O010 is resolved by the explicit Milestone 4 task requiring transaction detail; MI-O011 is bounded by the 100-item page cap and 366-day analytics limit. MI-O003 and MI-O007 through MI-O009 remain open for their dependent milestones.

MI-D009 was approved by the user on 2026-12-19 for the deterministic analytics implementation. Its runtime rules are: count successful `INCOMING` events once by event time; subtract successful linked `REFUND` and `REVERSAL` events in their own event periods; exclude failed/pending and lifecycle-status-only adjustment representations; mark results partial when unsupported/unknown records are excluded; validate adjustment sums against the original and avoid duplicate source transaction IDs; use trusted merchant context separately from request schemas. Exact money remains Decimal INR at two places; comparison percentages use Decimal `ROUND_HALF_UP` to two places and are null with a reason for a zero baseline. Relevant data dictionary, tool, JSON guidance, and test documentation now reference MI-D001/MI-D002 and preserve source-mapping/API-contract open decisions.

## Approval record

Approval record: user approved all eight proposals in the conversation. See PRE_IMPLEMENTATION_DECISIONS.md for rationale, alternatives, risks, affected specifications and examples. Original specifications remain unchanged and must be reconciled before implementing the affected contracts.

### MI-D010 implementation transcription (approved 2026-12-19)

- Session: `POST /api/v1/demo/session` accepts a persisted merchant UUID solely as a demo-selection request. The server resolves the merchant and signs a 30-minute HttpOnly, SameSite=Lax cookie. Signing secret comes from `MI_SESSION_SIGNING_SECRET` (minimum 32 bytes, no default). Secure cookies are mandatory outside development. Allowed browser origins are configured through `MI_ALLOWED_ORIGINS`; expense writes also require `X-CSRF-Token`.
- Envelope: `contract_version: "0.1"`, `request_id`, `status`, nullable `data` and `error`, and `meta.generated_at`. Errors carry `code`, `message`, `details[{field, issue}]`, and `retryable`. Request ID is also returned in `X-Request-ID`.
- Errors: validation 422, unauthenticated 401, missing or cross-merchant 404, idempotency conflict 409, database dependency unavailable 503, unexpected 500. Error responses do not disclose exception details.
- Paging: limit defaults to 25, offset to 0, maximum limit 100; responses include total and has_more. Sorts are allowlisted and include a deterministic ID tiebreaker.
- Money and records: monetary request/response values are decimal strings in INR; expenses use `YYYY-MM-DD` local expense dates. Transaction/expense list responses state availability and each row states provenance. Analytics results expose approved availability/provenance fields.
- Expenses: create accepts amount, INR currency, category UUID, expense_date and optional description; merchant ownership comes exclusively from the signed server session. `Idempotency-Key` is required (1–100 chars), scoped to the authenticated merchant and retained with the expense. Identical replay returns the existing expense; changed payload with the same key returns 409. P0 supports manual entry, list and categories only.
- Routes: health, demo session, me, dashboard summary, transaction list/detail, expense list/create/categories, expense breakdown and period comparison. Assistant route remains deferred to Milestone 8/9.
- Transaction detail exposes only stored fields; no unstored description is synthesized. Financial dashboard responses do not contain profit, operating-surplus or cash-available claims.
