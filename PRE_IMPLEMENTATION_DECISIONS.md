# Merchant Intelligence — Pre-Implementation Decision Proposals

**Status: ALL EIGHT PROPOSALS APPROVED BY THE USER.** Approval applies to the decisions as written here. The original specifications have not yet been updated to reflect these decisions, so contract implementation should wait until that reconciliation is completed. No application code, migrations, or APIs are included.

## Review basis

Reviewed AGENTS.md, all specifications currently present under docs/, and the latest audit in the conversation. IMPLEMENTATION_PLAN.md and DECISIONS.md did not exist when reviewed; this task creates DECISIONS.md as a pending log. All specifications are drafts. Do not treat this report as an approved source of truth.

## Decision 1 — Transaction and refund semantics

**Proposed answer — APPROVED**

Use canonical states SUCCESS, FAILED, PENDING, REFUNDED, PARTIALLY_REFUNDED, REVERSED, UNKNOWN; transaction direction/type; and optional original_transaction_id for adjustment records. Source status values require an explicit versioned mapping after source inspection. These rules do not presume any particular source representation.

- Successful incoming: incoming payment with canonical SUCCESS, accepted amount and no full reversal. Partial refunds remain separate linked adjustment events.
- Failed: known not completed; exclude from collections.
- Pending: unresolved outcome; exclude from collections, never coerce to success/failure.
- Refunded: full refund represented by linked refund event. Include original amount in gross collections and deduct refund from net in the period of the refund event.
- Partially refunded: one or more linked refund events less than original amount in aggregate; count original once and deduct recorded refund amount(s).
- Reversed: successful payment later explicitly voided by linked reversal event; deduct reversal once. If source represents the same event as both refund and reversal, map once or quarantine pending a source rule.
- Net collections: eligible successful incoming amounts minus linked refund and reversal amounts, attributed to each event’s timestamp period. Return gross, refunds, reversals and net separately.
- Amounts are non-negative magnitudes; direction/type determines increase/decrease. Do not encode refunds as negative amounts. Reject negative values unless an approved source mapping interprets them.
- Proposed INR P0 precision: exact decimal, at most two fractional digits, NUMERIC(12,2) or larger if approved range requires it. Reject excess precision; do not silently round source or entered money. Sums use exact Decimal without intermediate rounding. JSON money is a two-place decimal string. Display two places. If percentage is later approved, Decimal computation and presentation rounding HALF_UP to two places.

Examples (fictional): incoming success T1 1,000.00; incoming success T2 2,500.00; linked refund T3 to T2 300.00; pending T4 700.00; failed T5 900.00; linked reversal T6 to T1 400.00. If all events share the period: gross 3,500.00, refunds 300.00, reversals 400.00, net 2,800.00. A 600.00 payment fully refunded by a linked 600.00 refund contributes gross 600.00 and net 0.00. Actual source representation, linkage and event timestamps remain source-dependent.

Rationale: Supports deterministic reconciliation and prevents double-counting adjustments or including unresolved payments.

Alternatives: Net-only metric; attribute adjustments to original payment date; negative adjustment amounts; status-only refund. These simplify storage or display but impair auditability or risk double-counting.

Risks: Source may lack adjustment links, timestamps, or partial refund amounts. Event-date treatment may make original and refund fall in different periods. Status-only feeds cannot support these rules safely.

Documents affected: PRD-001, SCOPE-002, DATA-004, DICT-005, DB-006, PIPE-007, API-013, JSON-012, TOOL-010, LLM-008, PROMPT-009, EVAL-011, TEST-018, UI-015, SYSTEM-014.

**Approval status: APPROVED.** Canonical event model, event-period attribution, precision/rounding proposal, and requirement for explicit source mapping approved.

## Decision 2 — Reporting calendar

**Proposed answer — APPROVED**

- Business timezone Asia/Kolkata for the India demo. Store instants in UTC and preserve source timezone assumptions in provenance.
- Local day is midnight inclusive to next midnight exclusive. Week starts Monday. Calendar month starts on day one. Query instant ranges as [start, end-exclusive).
- Custom API dates are local calendar dates, start/end inclusive. Resolver returns start at local midnight and end-exclusive at midnight after end date.
- Dashboard default is current calendar month to date. Return resolved dates and timezone to UI.
- For named current/previous-month comparison use each calendar month and prominently expose both dates/lengths. For custom range, compare the immediately preceding equal-length interval. A month-to-date versus full previous month is not like-for-like; safest default comparison is equal elapsed days in the previous month, capped at its length. This choice needs product approval.
- Reject custom dates after today in business timezone. Proposed maximum custom range is 366 inclusive calendar days.

One backend resolver owns all semantics. Frontend submits period/date inputs and displays returned resolution; it does not independently alter period meaning. Database receives resolved UTC instants and trusted merchant scope. AI tools accept the same period schema and call the resolver; the model never resolves dates. Analytics return timezone, local dates and boundary convention.

Rationale: One explainable India calendar and half-open boundaries avoid timestamp precision edge errors.

Alternatives: UTC periods, Sunday-start weeks, rolling 7/30 days, inclusive timestamp ends. Each needs consistent business/UI agreement.

Risks: Month-to-date comparisons differ in duration; request-time reference instant must be stable. Generalized timezone support needs more tests.

Documents affected: PRD-001, SCOPE-002, DICT-005, DB-006, PIPE-007, API-013, JSON-012, TOOL-010, PROMPT-009, UI-015, JOURNEY-003, TEST-018, SYSTEM-014.

**Approval status: APPROVED.** Asia/Kolkata, Monday-start weeks, current month-to-date default, proposed comparison rules, future-date handling, and 366-day limit approved.

## Decision 3 — Demo authentication

**Proposed answer — APPROVED**

| Approach | Merchant selection | Security/isolation | Effort |
|---|---|---|---|
| A. Demo selection then server-bound session cookie | Select seeded demo merchant at sign-in; server validates and binds merchant to session | HttpOnly, Secure on HTTPS, SameSite, expiry/rotation and CSRF protection; all requests/tools use session context | Moderate |
| B. Seeded credentials per merchant | Authenticate fixed server-side user-to-merchant mapping | Clear mapping; requires credential handling, reset and login throttling | Moderate |
| C. Client sends merchant ID per API call | Easy switching | Unacceptable as identity evidence; browser can change it | Low, prohibited |

Recommend A for a controlled hackathon demo: login choice is untrusted until server checks allowlist; issue short-lived signed or opaque cookie bound to merchant. Add CSRF protections for writes, expiry, rotation and logout. Any local HTTP cookie exception must be environment-only. Seed two merchants and test cross-merchant denial. Never pass a hardcoded identity into general domain services.

Rationale: Simple switching with server authority and tenant tests.

Alternatives: B if individual demo credentials are needed; external OAuth is disproportionate without an approved identity provider.

Risks: Shared demo access is not production authentication. Cookie secrets and local exceptions must not leak into hosted configuration.

Documents affected: PRD-001, SCOPE-002, API-013, DB-006, SYSTEM-014, UI-015, JOURNEY-003, TEST-018, AIDEV-017.

**Approval status: APPROVED.** Demo selection with server-bound session and stated session/CSRF controls approved.

## Decision 4 — P0 API and JSON contract proposal

**Proposed answer — APPROVED.** Reconcile API-013, JSON-012 and TOOL-010 to this proposal before implementation.

Common proposal: base path /api/v1; JSON; uniform envelope on every application endpoint: contract_version, request_id, status, data, error, meta. Success has data and null error; failure has null data and structured error. Error fields: code, safe message, details list of field/issue, retryable. Stable codes proposed: VALIDATION_ERROR, UNAUTHENTICATED, FORBIDDEN, NOT_FOUND, CONFLICT, RATE_LIMITED, DEPENDENCY_UNAVAILABLE, INTERNAL_ERROR. Never expose SQL, secrets or stack traces.

Money uses decimal strings with explicit currency INR, two places; never JSON numbers. Percentages, if returned, use decimal strings or null plus undefined reason. Period request accepts named period or custom range; resolved response includes local dates, timezone, start instant, exclusive end instant and boundary convention. Proposed provenance: payment_transaction, merchant_entered, backend_derived, synthetic_fixture, estimate. Availability: available, no_records, partial, unavailable. Missing is never silently zero. Statuses follow Decision 1.

Lists use limit default 25/max 100 and offset default 0; stable timestamp then ID order; return limit, offset, total, has_more. Merchant identity is omitted from client request and server-derived.

P0 endpoint/data proposal:

- GET /api/v1/me: current authenticated demo merchant context.
- GET /api/v1/dashboard/summary: period; resolved period, currency, gross/refund/reversal/net components, recorded expense total, counts, per-metric provenance/availability. No profit field.
- GET /api/v1/transactions: period/status/type filters and pagination; canonical status, amount, currency, event time, safe provenance/source, approved linkage.
- Transaction detail endpoint only if UI retains the screen; merchant-scoped lookup.
- GET /api/v1/expenses and /expenses/categories: scoped records and approved categories.
- POST /api/v1/expenses: amount decimal string, INR, category ID, approved expense date representation, optional description and idempotency key; server sets merchant. Return persisted resource only after commit.
- GET /api/v1/analytics/expense-breakdown: period, total and per-category exact totals/counts, provenance and availability; reconcile to expense list.
- GET /api/v1/analytics/compare: two periods and metric enum collections, recorded_expenses, successful_transaction_count; return both resolved periods, values, absolute change, percentage or null/reason.
- POST /api/v1/assistant/messages: message and optional conversation ID, no merchant ID. Structured kind answer/clarification/unsupported/unavailable, message, period, metric values, provenance, limitations, optional conversation ID. Backend validates; all answer numbers derive from tool output.
- Conversation retrieval excluded unless persistence approved. Health endpoint exposes only safe readiness.

P0 AI tools: get_period_summary, get_expense_summary, get_expense_breakdown, compare_periods. Same period/money/provenance/availability definitions; server injects merchant; model never supplies merchant ID. Exclude surplus/cash tools. Align names and schemas with JSON sections 8.1–8.4 and assistant response contract.

Rationale: Contract consistency and typed provenance reduce drift and protect financial/tenant semantics.

Alternatives: Mixed envelopes, cursor pagination, direct resource returns, numeric percentages; all require explicit compatibility choices.

Risks: Exact schema and HTTP mappings still need review. Expense date and idempotency header/key semantics remain unsettled.

Documents affected: API-013, JSON-012, TOOL-010, DICT-005, DB-006, PRD-001, UI-015, PIPE-007, LLM-008, PROMPT-009, EVAL-011, TEST-018, SYSTEM-014.

**Approval status: APPROVED.** Proposed P0 endpoint inventory, envelope, enums, pagination approach, and contract alignment approved. Exact JSON field schemas still need to be transcribed into the original contract documents before implementation.

## Decision 5 — Expense source of truth

**Proposed answer — APPROVED: A, manual merchant-entered expenses only in P0.**

Expense belongs to authenticated merchant; backend sets merchant ID. P0 source is merchant-entered only. Use an approved seeded category taxonomy and enforce merchant/category integrity. Require per-merchant idempotency key; repeated identical request returns original result. Same key with different payload must return conflict. Define retention before implementation. P0 create/list only; no edits/deletion until audit/correction behavior is decided. Descriptions are untrusted, optional, bounded and safely rendered. Total is exact Decimal sum of valid, non-voided expenses by expense date in resolved period. Label “recorded expenses” and “entered by you”; never imply all costs. Empty records should be represented distinctly from unavailable data.

Alternative B supports manual and imported expenses, but requires source provenance, mapping, ownership, dedupe, reconciliation and conflict rules; duplicate records and completeness claims are risks.

Rationale: Clear ownership and simpler P0 lifecycle.

Risks: Users may mistake entered total for all business costs; UI language must prevent this. Need approved correction route before production use.

Documents affected: PRD-001, SCOPE-002, DATA-004, DICT-005, DB-006, PIPE-007, API-013, JSON-012, TOOL-010, UI-015, JOURNEY-003, TEST-018, SYSTEM-014.

**Approval status: APPROVED.** Manual-only P0 source, proposed categories, idempotency behavior, and create/list-only boundary approved.

## Decision 6 — AI assistant P0 questions

**Proposed answer — APPROVED.** Exclude cash activity and operating-surplus/profit questions.

| Question | Required tool/data | Expected response | Unsupported conditions |
|---|---|---|---|
| “How much did I collect this month?” | get_period_summary; mapped transaction events and approved adjustment rules | Net and optionally gross/refund/reversal, resolved period | Ambiguous status/refund mapping, partial/unavailable data |
| “How many successful payments last week?” | get_period_summary; status and count rules | Eligible successful incoming count and dates | Unresolved status/count or period rules |
| “How much have I recorded as expenses this month?” | get_expense_summary; scoped expense rows and resolver | Exact total labelled recorded expenses | No records or service unavailable; never imply no costs |
| “Which recorded expense category was highest?” | get_expense_breakdown; categorized scoped records | Highest category and value, deterministic tie handling | Empty/partial category data or uncategorized treatment unresolved |
| “Compare collections this month with last month.” | compare_periods; both periods and approved comparison policy | Values, changes, resolved ranges and duration caveat | Missing baseline, undefined percentage, unequal duration policy unresolved |
| “Compare recorded expenses across these periods.” | compare_periods; expense aggregates | Values and change under recorded-expense label | Missing/unavailable period or unsupported range |

“Show my transactions this week” should direct the user to the transaction list unless a read-only transaction retrieval AI tool is separately approved. Clarify ambiguous period only within supported intent; otherwise structured unsupported response. Tool values are the only source of numeric claims. Ollama unavailable returns explicit unavailable; non-AI flows keep working.

Rationale: Small testable question set grounded in P0 data.

Alternatives: Add surplus only after formula, input completeness and wording approval; add cash only with explicit cash records and clear coverage. Not proposed for P0.

Risks: Date interpretation errors and hallucinations; use shared period resolver, strict schemas, result grounding and regression/adversarial evaluation.

Documents affected: SCOPE-002, PRD-001, LLM-008, PROMPT-009, TOOL-010, JSON-012, API-013, EVAL-011, UI-015, JOURNEY-003, TEST-018, SYSTEM-014.

**Approval status: APPROVED.** Proposed bounded question/tool set and exclusions approved.

## Decision 7 — Deterministic synthetic dataset

**Proposed answer — APPROVED.** Fixtures are fictional, not source-format evidence. Use a hand-reviewed deterministic fixture and versioned manifest. Source mappings still require actual source inspection.

All records below use synthetic IDs/names, INR, Asia/Kolkata, periods January and February 2026.

Merchant records: SYN-M001 “Synthetic Chai Corner”; SYN-M002 “Synthetic Book Stall”.

Merchant 1 transactions:

| ID | Local time | Type/status | Amount | Link |
|---|---|---|---:|---|
| SYN-T001 | Jan 05 10:00 | incoming/SUCCESS | 1,000.00 | — |
| SYN-T002 | Jan 20 12:00 | incoming/SUCCESS | 2,500.00 | — |
| SYN-T003 | Jan 25 09:00 | incoming/FAILED | 900.00 | — |
| SYN-T004 | Jan 31 23:59 | incoming/PENDING | 700.00 | — |
| SYN-T005 | Feb 02 08:00 | refund/SUCCESS | 300.00 | T002 |
| SYN-T006 | Feb 05 11:00 | incoming/SUCCESS | 1,200.00 | — |
| SYN-T007 | Feb 10 14:00 | reversal/SUCCESS | 400.00 | T001 |
| SYN-T008 | Feb 28 23:59 | incoming/SUCCESS | 800.00 | — |
| SYN-T009 | Mar 01 00:00 | incoming/SUCCESS | 50.00 | — |

Merchant 2 transactions: SYN-T101 Jan 10 incoming/SUCCESS 4,000.00; SYN-T102 Feb 15 incoming/SUCCESS 3,000.00.

Proposed synthetic categories: CAT-RENT Rent; CAT-SUPPLY Supplies; CAT-UTIL Utilities; CAT-OTHER Other. Requires taxonomy approval.

Merchant 1 expenses: Jan SYN-E001 Supplies 200.00 Jan 06; SYN-E002 Rent 500.00 Jan 15; January total 700.00. Feb SYN-E003 Utilities 150.00 Feb 05; SYN-E004 Supplies 250.00 Feb 12; February total 400.00. Merchant 2: SYN-E101 Rent 1,000.00 Jan 10; SYN-E102 Other 300.00 Feb 16.

Expected results under Decision 1/2: Merchant 1 Jan gross/net collections 3,500.00, refunds 0, reversals 0, recorded expenses 700.00; failed 900 and pending 700 excluded. February gross 2,000.00, refund 300, reversal 400, net 1,300.00, recorded expenses 400. March 1 50.00 is excluded from February. Merchant 2 Jan/Feb collections 4,000.00/3,000.00 and expenses 1,000.00/300. T002’s refund falls in February, so event-period attribution leaves January unchanged. Tenant query must never return the other merchant’s rows. None of these are profit or cash available.

Manifest proposal: dataset_id/version, synthetic=true, generator/fixture revision and deterministic seed, creation timestamp, currency, timezone assumption, source description synthetic_fixture, schema version, per-entity counts, coverage periods, expected reconciliation totals, validation/rejection counts, duplicate policy/version, explicit fictional-data warning.

Negative/edge fixtures: duplicate import replay, unknown status, malformed/negative/excess-precision money, unlinked adjustment, zero-record period, period boundary, cross-merchant access. Rejected examples must be separate and excluded from totals.

Rationale: Reproducible aggregation and isolation tests without personal data.

Alternatives: Hand-maintained golden fixture versus seeded generator. Recommend explicit reviewed golden rows; add deterministic generation only if volume requires it.

Risks: Fictional values may be mistaken for real activity; label in manifest, UI and demo. Do not imply this models the unknown source format.

Documents affected: DATA-004, DICT-005, PIPE-007, DB-006, TEST-018, EVAL-011, SCOPE-002, SYSTEM-014, UI-015.

**Approval status: APPROVED.** Proposed fixture semantics, synthetic categories, expected arithmetic, and manifest contract approved for test/demo fixture design.

## Decision 8 — Financial claim boundary

**Proposed answer — APPROVED**

- Payment collections: say “Recorded payment collections,” with period/source and gross/refund/reversal/net definition; do not imply all channels or sales.
- Expenses: say “Recorded expenses” / “Expenses you entered”; never imply complete costs.
- Recorded expense total: exact sum of in-scope records in period. Empty means “No expenses recorded,” not “no costs incurred.”
- Operating-surplus estimate: exclude from P0. If later approved, label “Estimated operating surplus from recorded data,” publish formula, sources and missing cost categories; never call actual profit.
- Actual profit: no P0 metric or claim. Do not use profit/net profit/take-home/earned to mean collections minus recorded expenses.
- Cash available/balance: no P0 claim. Transactions do not prove settlement, bank balances, withdrawals, cash sales or current funds. Even explicit cash entries only support “cash activity recorded,” not cash on hand.

Safest P0 labels: “Recorded payment collections,” “Refunds recorded,” “Reversals recorded,” “Net recorded collections” with definition, and “Recorded expenses.” For profit/balance questions, explain that available records cannot establish full accounting profit or cash balance and offer supported metrics.

Rationale: Keeps claims within measured data coverage.

Alternative: Show collections minus recorded expenses with caveat; proposal excludes it because it is readily mistaken for profit and is not required for core MVP.

Risks: “Net collections” can be mistaken for settlement; define it as transaction-record arithmetic, not bank settlement, and test wording with users.

Documents affected: PRD-001, SCOPE-002, DICT-005, DATA-004, DB-006, API-013, JSON-012, TOOL-010, LLM-008, PROMPT-009, UI-015, EVAL-011, JOURNEY-003, SYSTEM-014.

**Approval status: APPROVED.** Proposed terminology and exclusion of operating-surplus, actual-profit, and cash-available claims from P0 approved.

## Decision 9 — Analytics event normalization

**Proposed answer — APPROVED by the user on 2026-12-19.**

- The analytics boundary accepts normalized transaction types `INCOMING`, `REFUND`, and `REVERSAL`; mapping external source values happens before analytics and remains source-dependent.
- Count an `INCOMING` record only when status is `SUCCESS`, once, in its event period. Successful transaction count follows the incoming event date and is unaffected by later adjustments.
- Count only `SUCCESS` linked `REFUND` and `REVERSAL` events. Deduct each event once in the adjustment's event period. Failed and pending events are excluded. Lifecycle-only statuses (`REFUNDED`, `PARTIALLY_REFUNDED`, `REVERSED`) are not adjustment events; exclude them and mark the affected result partial.
- Exclude unknown statuses/types and unsupported currencies and mark affected results partial. Return the excluded-record count. No matching records is `no_records`, distinct from a computed zero and from unavailable data.
- Require valid same-merchant links to successful incoming events. If cumulative successful adjustments exceed the original amount or duplicate source IDs conflict, exclude the affected adjustment group and mark the result partial. Exact replay duplicate source IDs are counted once and flagged partial. Rows without source IDs use their internal record IDs and are counted once.
- Analytics service input schemas do not contain merchant identity. Pass trusted server-resolved merchant identity as a separate required service argument and apply it in every repository query.
- Keep monetary sums exact in Decimal. Compare percentage changes with Decimal and `ROUND_HALF_UP` to two places; a zero comparison baseline returns no percentage and an explicit reason.

**Rationale:** Defines a deterministic normalized-event boundary without inventing a real source mapping, prevents duplicate or invalid adjustments from silently inflating results, and keeps tenant identity outside untrusted request input.

**Alternatives:** Calculate directly from source-specific status strings; count unlinked adjustments; accept duplicate source rows; or put merchant ID in analytics request schemas. These choices are ambiguous or weaken correctness/isolation.

**Risks:** Real imports need an approved source-specific mapping and may produce partial results until reconciled. Duplicate source identifiers are treated as data-quality signals.

**Documents affected:** DECISIONS.md, MI-DICT-005, MI-TOOL-010, MI-JSON-012, MI-TEST-018; analytics service and schema modules.

**Approval status: APPROVED.**

## Approval record

All eight proposals were approved by the user in the conversation:

1. Transaction states, linked adjustment model, event-period attribution, sign, INR precision and rounding.
2. Timezone, day/week/month rules, default period, comparison policy, future dates and range limit.
3. Demo identity/session approach and security controls.
4. API/JSON envelope, errors, enums, pagination, exact schemas, endpoints and versioning.
5. Expense source, taxonomy, idempotency, correction and create/list scope.
6. AI question/tool catalogue and explicit exclusion of surplus/cash.
7. Synthetic fixture, expected arithmetic, categories and manifest.
8. P0 financial wording and exclusion of actual-profit/cash-available claims.

The original specifications remain unchanged and still contain draft/open-decision wording. Reconcile them with these approved decisions before implementation; this brief alone does not replace their detailed schemas.
