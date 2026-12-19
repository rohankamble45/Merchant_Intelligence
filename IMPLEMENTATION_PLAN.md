# Paytm Merchant Intelligence — Implementation Roadmap

**Status:** Planning baseline only. No milestone is complete and no dates are assigned. Approved decisions in DECISIONS.md must be synchronized into detailed specifications before dependent implementation begins.

## Delivery rules

- Proposed modular monolith: React/TypeScript, Python/FastAPI, PostgreSQL, SQLAlchemy/Alembic, controlled Ollama adapter; verify repository toolchain before selecting versions.
- Backend owns authorization, period resolution and financial arithmetic. Use Decimal and NUMERIC; frontend formats backend totals only.
- Derive merchant from server-side authentication and scope every query, write, aggregate and AI tool.
- Label synthetic fixtures and separate transaction data, entered expenses, derived metrics and unavailable data.
- Keep tasks independently reviewable and testable. Record evidence in BUILD_LOG.md. Do not add unapproved dependencies, integrations, infrastructure or P1 features.
- If a consequential decision is missing or conflicting, record it in DECISIONS.md and stop dependent work.

## Milestone 0 — Repository foundation and developer environment

1. **Objective:** Establish reproducible development and reconcile approved decisions into reviewed contracts.
2. **Prerequisites:** MI-D001–MI-D008 approved; existing repo/toolchain inspected. Contract reconciliation precedes feature work.
3. **Files/modules:** README.md; selected dependency/config/lock files; safe environment template; affected docs/API-013, JSON-012, TOOL-010 and dependent specs; optional container files only if approved.
4. **Deliverables:** Toolchain/version and setup guide; environment/config guidance; startup/test commands; synchronized approved specifications; frozen P0 API/JSON/tool contracts; dependency/security baseline.
5. **Tests:** Setup/config smoke checks; available format/lint/type/test commands; contract consistency checks if available. Record real commands/results.
6. **Acceptance:** Setup is reproducible; no secrets committed; versions and configuration documented; contracts agree across specs; no unapproved integration assumed.
7. **Risks:** Proposed stack may not match installed tools; contract detail still needs transcription; dependency/version conflicts.
8. **Dependencies:** Approved decisions; repository inventory; team confirmation of stack and service approach.
9. **Non-goals:** Product features, migrations, production deployment, real integrations, model selection.
10. **Human approval:** Confirm stack/versions, dependencies, local DB/container approach and review synchronized contracts before proceeding.

## Milestone 1 — Dataset inspection, validation, and synthetic fixtures

1. **Objective:** Establish trusted data assumptions and reproducible demo/test records.
2. **Prerequisites:** Milestone 0 contract sync; authorized source file if source import is in scope. Synthetic-only work needs no real data.
3. **Files/modules:** data manifests/fixtures; backend ingestion modules; scripts for validation/import; tests and pipeline docs as approved.
4. **Deliverables:** Source inventory where provided; explicit field mapping; canonical parsing/validation; status and adjustment mapping; duplicate/replay behavior; two-merchant deterministic synthetic fixture; manifest and reconciliation/rejection report.
5. **Tests:** Valid/invalid schemas; money precision; unknown status; linked/unlinked adjustment; duplicate replay; multiple merchants; period boundaries; accepted/rejected reconciliation.
6. **Acceptance:** Golden fixture reproduces approved totals; synthetic data is labeled; rejected rows do not aggregate; reruns are deterministic; no guessed source fields.
7. **Risks:** No verified source data currently present; synthetic model may be mistaken for actual source format; bad mappings distort totals.
8. **Dependencies:** Milestone 0; approved Decisions 1 and 7; data authorization if importing real data.
9. **Non-goals:** Import UI, production connectors, inferred mappings, cash records.
10. **Human approval:** Approve real-source mappings, rejection/duplicate policy, fixture and manifest before shared demo use.

## Milestone 2 — Database schema, migrations, and seed data

1. **Objective:** Persist approved merchants, transaction events, categories and expenses with integrity/isolation.
2. **Prerequisites:** Milestone 1 canonical records; approved schema, precision, status/event and expense rules.
3. **Files/modules:** backend models, repositories, migration location, seed scripts, DB integration tests.
4. **Deliverables:** PostgreSQL schema/migration strategy; NUMERIC money; merchant ownership; adjustment links; category integrity; indexes and repeatable synthetic seeds.
5. **Tests:** Migration up/down where supported; FK/constraints; precision; idempotency; merchant/category consistency; seed repeatability; cross-merchant denial.
6. **Acceptance:** Schema matches approved dictionary; merchant-owned data is scoped; no float money columns; synthetic seeds are reproducible.
7. **Risks:** Premature schema lock; cascade/deletion and idempotency choices; optional RLS complexity.
8. **Dependencies:** Milestones 0–1 and approved DB design.
9. **Non-goals:** Production migration, RLS unless selected, conversation persistence unless approved.
10. **Human approval:** Review migration/schema and retention/deletion behavior before applying to shared or persistent environments.

## Milestone 3 — Backend domain models and deterministic analytics

1. **Objective:** Implement the authoritative financial and period calculation layer, independent of HTTP/UI.
2. **Prerequisites:** Approved metrics, status/refund rules and calendar; Milestone 2 persistence/fixtures.
3. **Files/modules:** backend domain/value types, analytics and period services, repositories and unit tests.
4. **Deliverables:** Decimal collection components/net; recorded expense totals/breakdown; approved comparisons; no-records/partial/unavailable distinctions; one resolver for periods.
5. **Tests:** Golden arithmetic; status/refund/reversal cases; timestamp boundaries; missing vs zero; merchant scope; category reconciliation; zero comparison baseline.
6. **Acceptance:** Fixture results match exactly; no floats/LLM in calculation; trusted merchant context required; reconciliation holds.
7. **Risks:** Date resolver drift, double-counted adjustments, domain/schema mismatch.
8. **Dependencies:** Milestones 1–2; Decisions 1–2, 5 and 8.
9. **Non-goals:** Surplus, actual profit, cash balance, forecast, client calculations.
10. **Human approval:** Product/finance review golden cases and wording before metrics are exposed.

## Milestone 4 — Backend REST API

1. **Objective:** Expose authenticated P0 services under the frozen contract.
2. **Prerequisites:** Approved contract; Milestones 2–3; approved demo session design.
3. **Files/modules:** backend API routes/schemas/dependencies, session/auth service, safe errors/config, contract/integration tests.
4. **Deliverables:** Identity, dashboard, transaction list, expense/category, breakdown, comparison and health endpoints; idempotent expense creation; envelope, errors, filters and pagination.
5. **Tests:** Contract/schema; auth/CSRF; error mapping; filters/pagination; idempotency; cross-merchant resource/aggregate tests; safe error disclosure.
6. **Acceptance:** Protected endpoints use server-resolved merchant; responses match approved schemas; client merchant IDs cannot grant access; money is decimal-string JSON.
7. **Risks:** Schema drift, insecure cookie settings, accidental breaking changes.
8. **Dependencies:** Milestones 0, 2, 3; Decisions 3–5.
9. **Non-goals:** Paytm/payment integrations; conversation retrieval unless approved; detail endpoint if screen excluded.
10. **Human approval:** Security/contract review before frontend integration or shared demo exposure.

## Milestone 5 — Frontend application shell and dashboard

1. **Objective:** Deliver the responsive shell and dashboard backed by approved API responses.
2. **Prerequisites:** Frontend toolchain/contracts and Milestone 4 identity/dashboard APIs.
3. **Files/modules:** frontend app/layout/navigation, shared API client, dashboard feature, types/styles/tests.
4. **Deliverables:** Demo entry/session handling; period selection; summary cards; provenance; loading, empty, partial, error and unavailable states.
5. **Tests:** Component/API states; keyboard/accessibility; responsive viewports; types; confirm no authoritative browser arithmetic.
6. **Acceptance:** Values/resolved periods match backend; source/limits visible; unauthorized state never falls back to another merchant; no profit implication.
7. **Risks:** Collection wording mistaken for settlement; session/CSRF integration defects.
8. **Dependencies:** Milestone 4 API and Milestone 3 analytics.
9. **Non-goals:** Transaction/expense journeys, comparison screen, assistant.
10. **Human approval:** Review financial labels and demo sign-in UX.

## Milestone 6 — Transactions and expense management

1. **Objective:** Complete scoped transaction browse and manual expense create/list flows.
2. **Prerequisites:** Milestones 1–5; approved fields/status display/categories/idempotency.
3. **Files/modules:** frontend transaction/expense features; backend services/routes if gaps; tests/UI copy.
4. **Deliverables:** Filtered/paginated transaction list; detail only if retained; expense list/form/categories; safe retry and confirmed-save state.
5. **Tests:** Filters/pagination/statuses; amount validation; same-key retry/conflicting payload; tenant isolation; UI empty/error/loading; no optimistic save claims.
6. **Acceptance:** All records scoped; success only after backend confirmation; exact money strings and recorded-expense labels.
7. **Risks:** Sensitive descriptions, client-only duplicate control, confused identity fields.
8. **Dependencies:** Milestones 2, 4, 5.
9. **Non-goals:** Edit/delete, imported expenses, payment execution, settlement.
10. **Human approval:** Approve detail fields or correction behavior beyond create/list.

## Milestone 7 — Dashboard analytics and period comparison

1. **Objective:** Complete expense category breakdown and comparison UI/API.
2. **Prerequisites:** Milestones 3–6; approved calendar/comparison contract.
3. **Files/modules:** backend analytics/API tests; frontend breakdown/comparison features, chart/table components.
4. **Deliverables:** Category totals; comparison for approved metrics; resolved dates/currency; undefined percentage reasons and accessible text alternative.
5. **Tests:** Aggregate reconciliation; category sums; boundaries; no-records/unavailable; zero baseline; unequal intervals; UI/API parity.
6. **Acceptance:** Backend supplies all authoritative values; no frontend aggregates; ranges/caveats visible; missing data not rendered as zero.
7. **Risks:** Different data coverage, charts implying missing dates are zero, misleading percentage.
8. **Dependencies:** Milestones 3–6; Decisions 1–2 and frozen API.
9. **Non-goals:** Forecast, trend analytics, surplus, profit, cash position.
10. **Human approval:** Review comparison wording and chart treatment.

## Milestone 8 — Ollama integration and approved AI tools

1. **Objective:** Provide local inference behind a backend adapter with allowlisted read-only analytics tools.
2. **Prerequisites:** Milestones 0–4 and 7; model tested on demo hardware; approved prompts/tools/questions.
3. **Files/modules:** backend AI adapter, prompt builder, registry/dispatcher, validators/config; tests and versioned eval metadata.
4. **Deliverables:** Bounded client/timeouts; tool allowlist; server-injected merchant/period; validated args/results; unavailable fallback; safe logging.
5. **Tests:** Unknown tool/arguments; injected merchant; cross-tenant; prompt injection; malformed output; timeout/unavailable; numeric grounding; eval replay.
6. **Acceptance:** Only approved tools execute; no model SQL/network/shell/write action; values come from deterministic service; non-AI flows work offline from Ollama.
7. **Risks:** Model capability/latency, hardware, data exposure, ungrounded paraphrase.
8. **Dependencies:** Milestones 0, 3, 4, 7; Decision 6; verified Ollama/model.
9. **Non-goals:** Cash/surplus tools, arbitrary SQL, model training, browser-to-Ollama calls.
10. **Human approval:** Approve runtime/model, privacy settings, prompt and evaluation gate before enabling.

## Milestone 9 — AI assistant interface and evaluation

1. **Objective:** Deliver supported assistant UX with safe unsupported behavior and evaluation evidence.
2. **Prerequisites:** Milestone 8; shell from Milestone 5; reviewed copy/evaluation baseline.
3. **Files/modules:** frontend assistant feature, API types/client, eval cases/reports, UI/accessibility tests.
4. **Deliverables:** Message form, suggestions, answer/clarification/unsupported/unavailable states, period/provenance display, safe rendering, versioned eval report.
5. **Tests:** Catalogue and unsupported questions; injection; tool failures; response schema; safe rendering; keyboard/accessibility; Ollama unavailable.
6. **Acceptance:** UI renders only validated response; unsupported claims refused; numeric facts match tools; core features survive model outage.
7. **Risks:** Evaluation threshold/owner needs confirmation; confusing language; model upgrade regression.
8. **Dependencies:** Milestones 5 and 8; Decision 6 and EVAL-011.
9. **Non-goals:** Persisted history unless approved; general financial advice; unsupported questions.
10. **Human approval:** Review responses and thresholds before release/demo.

## Milestone 10 — End-to-end integration and security verification

1. **Objective:** Verify journeys, calculations and security across layers.
2. **Prerequisites:** Milestones 1–9; stable test environment and synthetic fixtures.
3. **Files/modules:** integration/e2e/security tests, fixtures/config, test documentation.
4. **Deliverables:** Full P0 journey tests; cross-tenant suite; regression/smoke reports; issue list.
5. **Tests:** Browser/API/database flows; all cross-merchant resource/tool paths; idempotency/replay; financial reconciliation; accessibility/responsive checks; configured security scans.
6. **Acceptance:** P0 journeys pass on synthetic data; totals reconcile; all cross-tenant attempts denied; failures are safe and do not fabricate data.
7. **Risks:** Environment-only defects; single happy path misses tenant leaks; brittle e2e.
8. **Dependencies:** Milestones 1–9.
9. **Non-goals:** Production security certification, scale claims, real merchant data, unapproved integrations.
10. **Human approval:** Security/product review of findings and any accepted residual risks.

## Milestone 11 — Hackathon demo preparation

1. **Objective:** Prepare a repeatable, clearly labeled demo with tested fallback.
2. **Prerequisites:** Milestone 10 accepted; target host/hardware selected; model tested.
3. **Files/modules:** README/runbook, placeholder environment template, seed/reset/start scripts, smoke checks, limitations.
4. **Deliverables:** Setup/reset steps; synthetic seeding; model readiness check; demo script; Ollama-outage fallback; clean logs.
5. **Tests:** Fresh setup rehearsal; reset/reseed; smoke test; cold/warm model latency; outage exercise; tenant and financial golden cases.
6. **Acceptance:** Fresh setup follows docs; synthetic labeling visible; claims accurate; no secrets; fallback honest; no implied unapproved integration.
7. **Risks:** Model download/hardware/network; stale fixtures; demo credential leakage; untested host config.
8. **Dependencies:** Milestone 10; approved topology, model and demo access.
9. **Non-goals:** Production launch, SLA/scale guarantees, production Paytm access.
10. **Human approval:** Demo owner accepts runbook, known limitations, data display and readiness.

## Dependency graph

~~~mermaid
flowchart TD
  M0[Milestone 0: Foundation and contract sync] --> M1[Milestone 1: Dataset and fixtures]
  M0 --> M2[Milestone 2: Database and seeds]
  M1 --> M2
  M2 --> M3[Milestone 3: Domain and analytics]
  M3 --> M4[Milestone 4: REST API]
  M4 --> M5[Milestone 5: App shell and dashboard]
  M5 --> M6[Milestone 6: Transactions and expenses]
  M4 --> M6
  M3 --> M7[Milestone 7: Breakdown and comparison]
  M6 --> M7
  M4 --> M8[Milestone 8: Ollama and tools]
  M7 --> M8
  M5 --> M9[Milestone 9: Assistant UI and evaluation]
  M8 --> M9
  M6 --> M10[Milestone 10: E2E and security]
  M7 --> M10
  M9 --> M10
  M10 --> M11[Milestone 11: Demo preparation]
~~~

## Change control

Do not mark a milestone complete without evidence in BUILD_LOG.md. Record real commands/results; never infer tests passed. If implementation exposes a business, security or contract conflict, log exact conflict, impact and safe option in DECISIONS.md and pause dependent work. Temporary assumptions require explicit approver and scope; this plan authorizes none.
