# Paytm Merchant Intelligence — Agent Instructions

Use this file as durable guidance for all work in this repository. The detailed, draft specifications in `docs/` remain authoritative for feature-level requirements; consult the relevant documents before changing a feature or contract.

## Product and MVP

Build a merchant-facing intelligence prototype for reviewing payment records represented by the supplied dataset, recording expenses, viewing backend analytics, and asking a bounded natural-language assistant. The MVP is a demo, not a production Paytm integration or accounting system. Keep work within the approved P0 scope; defer P1 and out-of-scope features unless explicitly approved. Never imply visibility into competitor UPI activity, cash transactions, bank balances, or other unavailable sources.

## Proposed architecture and repository

The specifications propose a modular monolith: React + TypeScript frontend; Python + FastAPI backend; PostgreSQL with SQLAlchemy and migrations; controlled backend Ollama adapter. Treat these as proposals and inspect existing files/tooling before implementing; do not replace the stack or introduce services without approval. Keep UI, API routes/schemas, domain calculations, persistence, ingestion, AI orchestration/tools, and Ollama integration in their appropriate boundaries.

Current top-level areas: `backend/` (API/domain/persistence), `frontend/` (web client), `data/` (datasets/fixtures), `scripts/` (development and import utilities), `tests/` (automated checks), and `docs/` (specifications). Inspect actual contents first; preserve existing organization and user work. `README.md` and the root `AGENTS.md` are repository-level guidance.

## Implementation standards

- Backend owns business rules, period resolution, authorization, analytics, and every authoritative financial calculation. Keep route handlers thin; use typed schemas, explicit service/repository boundaries, dependency injection, safe structured errors, and no swallowed exceptions.
- Use Python `Decimal` and database `NUMERIC`/`DECIMAL` for money. Never use binary floating-point for authoritative monetary values; preserve decimal strings in JSON where contracts specify them. The frontend displays backend values and does not compute authoritative totals, percentages, or comparisons.
- Resolve merchant identity from authenticated server-side context and pass it through every read, write, aggregate, export, and AI tool. Never treat a browser-provided merchant ID as proof of identity. Add cross-merchant denial tests for scoped behavior.
- Clearly label observed transaction data, merchant-entered expenses, backend-derived analytics, estimates, and unavailable data. Missing is not zero unless an approved definition explicitly says so. Never call collections less recorded expenses actual profit; an incomplete operating-surplus measure must remain explicitly an estimate.
- Keep frontend feature-oriented, typed to API contracts, accessible, responsive, and explicit about loading, empty, partial, unavailable, and error states. Never call Ollama or payment services directly from browser code.
- Do not invent Paytm APIs, credentials, transaction fields, business definitions, or source data. Use synthetic or authorized anonymized fixtures, label synthetic/demo data, track provenance and import assumptions, validate schema/types/statuses/duplicates, and reconcile accepted/rejected records. Do not fabricate missing values.

## Contracts, database, and LLM

Treat approved API, JSON, schema, and business definitions as versioned contracts. Do not silently change endpoints, fields, enums, status treatment, amount signs, rounding, periods, or persistence schema. Validate requests, database writes, tool arguments, and model output at boundaries; return safe structured errors without SQL, stack traces, secrets, or internal exception details. Use migrations for schema changes and preserve merchant/category referential integrity.

The browser talks only to the application backend. The backend calls Ollama through a small controlled adapter; keep core non-AI journeys usable when the model is unavailable. The LLM may interpret supported questions and explain validated results, but must not calculate financial totals, alter tool results, generate/execute unrestricted SQL, or invoke unapproved tools. Dispatch only registered backend analytics tools with validated arguments and trusted merchant scope. Treat prompts, user content, and model output as untrusted; follow `MI-LLM-008`, `MI-PROMPT-009`, `MI-TOOL-010`, and `MI-EVAL-011`. Confirm the actual Ollama version/model/capabilities before relying on them.

## Tests, security, and dependencies

Follow `MI-TEST-018` and the relevant contract-specific test requirements. Cover financial boundaries, status/refund handling only as approved, period/timezone edges, missing versus zero, ingestion validation/reconciliation/duplicates, API contracts/errors, merchant isolation, frontend states, and AI tool/schema/security failures. Run the narrow relevant checks and report the exact commands/results; never claim checks passed if they were not run. Use synthetic fixtures in tests.

Minimize dependencies; explain the concrete need, alternatives, maintenance/security impact, and approval needed before adding one. Pin or constrain versions using the repository’s existing mechanism. Never commit secrets, credentials, real merchant/customer data, or unnecessary personal data. Validate and constrain external inputs, avoid unsafe deserialization/rendering, and do not weaken authentication or isolation for demo convenience.

## Change control and unresolved decisions

Inspect the repository, relevant docs, implementation, and tests before editing. Make the smallest coherent change, review the complete diff, update docs/tests when contracts or behavior require it, and leave unrelated user changes untouched. Do not delete or overwrite existing work. Do not commit or alter branches unless asked.

When specifications conflict or omit a decision: identify the exact documents/sections and conflict or gap, explain its impact, propose a safe option, and ask for human approval before proceeding if it affects business logic, security, architecture, or data/API/schema contracts. Do not resolve ambiguity by choosing the easiest implementation. Source-of-truth order: explicit recent team decision; approved product/technical documents; existing implementation/tests when non-conflicting; official documentation for installed versions; agent inference. The listed documents are marked draft, so do not treat proposals/open decisions as approval.

## Definition of done

A coding task is done when its requirement and relevant contracts are understood; implementation follows the established architecture and isolation/financial rules; applicable tests/checks are run and accurately reported (or limitations stated); required docs and migrations are updated; the diff contains no unrelated or destructive changes; and the handoff lists changed files, behavior/contracts affected, verification results, and unresolved decisions.

## Specification index and known gap

Read applicable details in `docs/MI-PRD-001_Product_Requirements_Document.md`, `MI-SCOPE-002_MVP_Scope_Definition.md`, `MI-DATA-004_Dataset_Specification.md`, `MI-DICT-005_Data_Dictionary.md`, `MI-DB-006_Database_Design.md`, `MI-PIPE-007_Data_Processing_Pipeline.md`, `MI-LLM-008_LLM_Architecture.md`, `MI-PROMPT-009_Prompt_Specification.md`, `MI-TOOL-010_AI_Tool_Definitions.md`, `MI-EVAL-011_AI_Evaluation_Specification.md`, `MI-JSON-012_JSON_Schema_Specification.md`, `MI-API-013_API_Specification.md`, `MI-SYSTEM-014_System_Architecture.md`, `MI-UI-015_UI_UX_Specification.md`, `MI-CODE-016_Coding_Standards.md`, `MI-AIDEV-017_AI_Development_Guidelines (1).md`, and `MI-TEST-018_Testing_Strategy (1).md`. `MI-JOURNEY-003_User_Journeys.md` provides cross-feature flows. These specifications are drafts; follow their proposed stack as guidance and treat listed open decisions as unresolved until approved.
