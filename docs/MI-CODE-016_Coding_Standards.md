# Coding Standards

**Document ID:** MI-CODE-016\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence\
**Date:** 19 December 2026

------------------------------------------------------------------------

## 1. Purpose

Define consistent engineering standards for the Merchant Intelligence
MVP so that the team can build, review, test, and integrate code
predictably.

These standards are proposed for the hackathon implementation. Reconcile
them with the actual repository, installed toolchain, and team decisions
before enforcement. Do not introduce tooling or dependencies solely
because they appear in this document.

## 2. Scope

Applies to: - React and TypeScript frontend. - Python and FastAPI
backend. - PostgreSQL persistence and database migrations. - Data
ingestion and processing. - LLM/Ollama adapter and approved AI tools. -
Automated tests, configuration, logging, and deployment files.

## 3. Engineering principles

1.  Correctness before cleverness.
2.  Explicit contracts before implementation.
3.  Small, reviewable changes.
4.  Deterministic financial calculations.
5.  Server-side merchant isolation.
6.  Fail safely; do not hide errors.
7.  Tests for business rules and security boundaries.
8.  Avoid premature abstraction and unnecessary microservices.
9.  Keep external dependencies behind clear interfaces.
10. Never let an AI-generated code change silently redefine product
    behaviour.

## 4. Repository and module organisation

Use a modular monolith for the MVP unless the team explicitly approves a
different architecture.

Proposed top-level structure:

``` text
merchant-intelligence/
  frontend/
  backend/
  data/
    samples/
    schemas/
  docs/
  scripts/
  tests/
  .env.example
  .gitignore
  README.md
```

The actual repository may differ. Inspect the current structure and
extend it rather than duplicating or replacing it.

Backend modules should separate API routes and schemas, authentication
and merchant context, domain logic, analytics, persistence, ingestion,
AI orchestration, the Ollama adapter, configuration, and observability.

Frontend modules should separate routes, feature screens and state,
reusable components, API clients and types, and presentation utilities.

Avoid circular imports and cross-feature access to internal
implementation details.

## 5. Naming conventions

### Python

-   Modules and functions: `snake_case`.
-   Classes: `PascalCase`.
-   Constants: `UPPER_SNAKE_CASE`.
-   Use descriptive names that express domain meaning.

``` python
def get_period_summary(...):
    ...

class ExpenseRepository:
    ...

DEFAULT_PAGE_SIZE = 25
```

### TypeScript

-   Variables and functions: `camelCase`.
-   Components and types: `PascalCase`.
-   Use clear boolean names such as `isLoading` or `hasError`.
-   Avoid vague names when a domain-specific name is practical.

### Database

-   Use consistent `snake_case` table and column names.
-   Keep table naming consistent with the established repository.
-   Name indexes and constraints descriptively.

## 6. Type safety and data contracts

-   Add Python type annotations to public functions and service
    boundaries.
-   Use Pydantic models for API validation where appropriate.
-   Use TypeScript types/interfaces for API contracts and component
    props.
-   Avoid `Any`, untyped dictionaries, and TypeScript `any` unless a
    documented boundary makes them unavoidable.
-   Validate untrusted input at system boundaries.
-   Keep API schemas aligned with `MI-JSON-012` and `MI-API-013`.
-   Do not duplicate contract definitions without a clear source of
    truth.
-   Handle unknown enum values and unexpected response shapes safely.

A type annotation does not replace runtime validation of external data.

## 7. Financial data and calculation standards

These rules are mandatory.

### 7.1 Money representation

-   Use Python `Decimal` for financial arithmetic.
-   Use PostgreSQL `NUMERIC`/`DECIMAL` for stored monetary values.
-   Use decimal strings in JSON contracts where specified.
-   Do not use binary floating-point (`float`) for authoritative
    financial calculations.
-   Do not convert a monetary decimal string to JavaScript `number` for
    arithmetic.
-   Apply currency precision and rounding rules only after approval and
    documentation.

### 7.2 Calculation ownership

-   Backend domain/analytics services own financial calculations.
-   Frontend code formats and displays returned values; it does not
    independently recompute authoritative totals.
-   LLM output is never the source of a financial value.
-   Database aggregation and application calculations must follow the
    same approved definitions.

### 7.3 Metric definitions

Before implementing a metric, document its formula, included and
excluded statuses, refund/reversal treatment, date/time boundary and
timezone, currency assumptions, missing-data behaviour, rounding
behaviour, and whether it is observed, derived, or estimated.

Do not guess any of these rules.

### 7.4 Terminology

Do not label collections less recorded expenses as actual profit. Use a
descriptive label and explain that unrecorded costs and other income
sources may be missing.

## 8. Python and backend standards

-   Follow PEP 8 style conventions.
-   Keep route handlers thin; delegate business logic to services.
-   Keep SQL/data-access code in repository or persistence modules.
-   Use dependency injection for database sessions and request-scoped
    merchant context.
-   Use explicit transaction boundaries for writes.
-   Do not swallow exceptions.
-   Map domain-specific errors to safe API responses.
-   Avoid blocking operations inside asynchronous request handlers
    unless deliberately managed.
-   Use structured logging; never log secrets or unnecessary personal
    data.
-   Keep configuration outside source code.
-   Add database changes through versioned migrations.
-   Make import and write operations idempotent where required by the
    data contract.

Example service boundary (illustrative, not a final required signature):

``` python
def calculate_period_summary(
    transactions: list[Transaction],
    expenses: list[Expense],
    period: ReportingPeriod,
) -> PeriodSummary:
    """Return a deterministic summary using approved metric definitions."""
```

## 9. TypeScript and frontend standards

-   Enable strict TypeScript settings where compatible with the existing
    project.
-   Avoid `any`; prefer explicit types and safe narrowing.
-   Keep components focused on one responsibility.
-   Separate data fetching from reusable presentational components.
-   Centralise API communication and error handling.
-   Handle loading, empty, partial, and error states explicitly.
-   Use semantic HTML and accessible labels.
-   Avoid storing server-derived financial values as independently
    editable client state.
-   Do not put API secrets or internal service credentials in frontend
    code.
-   Do not call Ollama or unapproved payment services directly from
    browser code.

## 10. Database and persistence standards

-   Use migrations for schema evolution.
-   Define primary keys, foreign keys, unique constraints, and check
    constraints deliberately.
-   Add indexes based on actual query patterns and explain the reason.
-   Scope data access by authenticated merchant context.
-   Do not trust a merchant identifier supplied by the browser as
    authorisation.
-   Use parameterised queries or a safe ORM query interface.
-   Avoid raw SQL string concatenation.
-   Review deletion and update behaviour for auditability and
    referential integrity.
-   Keep seed and synthetic fixture data separate from production-like
    configuration.

## 11. API standards

-   Follow the versioned application API contract.
-   Use consistent request and response schemas.
-   Validate path, query, and body parameters.
-   Use appropriate HTTP status codes.
-   Return safe, structured error responses.
-   Keep internal exception details out of client responses.
-   Document pagination, sorting, filtering, and date/time semantics.
-   Avoid breaking changes without explicit versioning or team approval.
-   Do not describe application-owned endpoints as Paytm production
    APIs.

## 12. AI and LLM integration standards

-   Access Ollama through a backend adapter/provider interface.
-   Keep prompts versioned and reviewed.
-   Use only approved backend analytics tools.
-   Never allow the LLM to execute arbitrary SQL or access unrestricted
    database connections.
-   Validate tool arguments before execution.
-   Enforce merchant identity in backend code, outside model control.
-   Treat user messages, imported descriptions, and model output as
    untrusted input.
-   Calculate financial values deterministically before asking the LLM
    to explain them.
-   Validate model output against the response contract.
-   Provide a safe fallback when the model is unavailable or returns
    invalid output.
-   Do not fabricate answers when a tool fails or data is unavailable.
-   Do not expose system prompts, credentials, internal stack traces, or
    other merchants' data.

The model may interpret intent and explain approved results. It is not
an authority for financial calculations, access control, or business
policy.

## 13. Error handling

-   Fail explicitly and close to the source of the error.
-   Distinguish validation, not-found, conflict, unauthorised,
    dependency, and internal errors.
-   Preserve actionable diagnostic context in protected server logs.
-   Return only safe and useful messages to the client.
-   Do not convert exceptions into empty lists or zero-valued financial
    summaries.
-   Retry only operations that are safe to retry or protected by
    idempotency.
-   Ensure an LLM failure does not disable unrelated dashboard or
    expense functionality.

## 14. Logging and observability

Log useful operational events such as request correlation identifier,
route or operation name, outcome and duration, import/job identifier
where relevant, and AI provider/model version where appropriate.

Do not log passwords, tokens, API keys, secrets, full prompts or user
messages by default, unnecessary personal/customer data, or full
transaction records when a minimal identifier or aggregate is
sufficient.

Define retention and access policies before storing sensitive diagnostic
data.

## 15. Testing standards

Tests should cover: - Unit tests for domain calculations and
validation. - API tests for request/response contracts and error
mapping. - Database integration tests and migrations. - Dataset
ingestion, duplicate detection, and reconciliation. - Merchant isolation
and cross-merchant access denial. - AI tool argument validation and
output schema validation. - LLM evaluation and adversarial cases. -
Frontend interactions and UI states. - End-to-end core merchant
journeys.

Financial calculations require boundary tests for zero values, decimal
precision, date boundaries and timezone transitions where relevant,
failed/pending/refunded/reversed records, missing data, empty periods,
duplicate records, and multiple merchants.

A passing happy-path test is not sufficient evidence of correctness or
security.

## 16. Code review and change management

Before merging, reviewers should check: - Does the change meet an
approved requirement? - Are contracts and metric definitions
preserved? - Is merchant isolation enforced? - Are financial
calculations deterministic? - Are error and empty states handled? - Are
tests included and meaningful? - Are dependencies justified? - Are
configuration and secrets handled safely? - Does documentation need
updating?

Keep pull requests focused. Explain behaviour changes, migration impact,
test evidence, and unresolved risks.

## 17. Dependencies and configuration

-   Pin or constrain dependency versions using the repository's chosen
    package-management approach.
-   Avoid adding a dependency for a small function that can be
    implemented safely with existing tools.
-   Review licences and maintenance status for new dependencies.
-   Keep secrets out of source control.
-   Provide a safe `.env.example` with placeholder values only.
-   Validate required configuration at application startup.
-   Separate development, test, and demo configuration.
-   Do not assume the Ollama model name, hardware requirements, or
    production endpoint until confirmed.

## 18. Documentation standards

Update documentation when changing API contracts, database schema,
metric definitions, dataset mappings or statuses, AI tool definitions or
prompt versions, environment variables, setup/test/deployment steps, or
user-visible behaviour.

Use clear examples marked as illustrative when they are not actual
production data.

## 19. Git and commit practices

Proposed practices: - Use short, descriptive branch names. - Make small
commits with clear intent. - Avoid committing generated files, local
databases, secrets, or personal environment files. - Keep synthetic
fixtures clearly labelled. - Review staged changes before committing. -
Do not rewrite shared history without team agreement.

Suggested commit format:

``` text
<type>: <short description>
```

Examples:

``` text
feat: add expense creation endpoint
fix: enforce merchant scope in transaction query
test: cover refund aggregation rules
docs: clarify assistant response contract
```

## 20. Mandatory instructions for AI coding tools

1.  Inspect the repository before proposing or changing files.
2.  Read the relevant product and technical documents before
    implementation.
3.  Do not invent endpoints, fields, enums, categories, formulas,
    authentication behaviour, or data-source capabilities.
4.  Do not silently change an approved contract or architecture.
5.  Ask for clarification or report the exact conflict when a
    requirement is unresolved.
6.  Use `Decimal` and database decimal types for financial arithmetic.
7.  Keep authoritative financial calculations in backend domain
    services.
8.  Enforce merchant isolation on the server for every data access path.
9.  Do not allow model-generated SQL or unrestricted tool execution.
10. Add tests for every new business rule, API behaviour, and security
    boundary.
11. Do not hide errors by returning zero, empty data, or success
    responses.
12. Do not add dependencies or services without explaining why they are
    needed.
13. Update relevant documentation when contracts or behaviour change.
14. Summarise files changed, tests run, results, and unresolved issues
    after completing a task.
15. Never claim that a test passed unless it was actually executed and
    its result inspected.

## 21. Definition of done

A code change is complete when it satisfies an approved requirement,
follows the repository's established structure and these standards,
preserves contracts and business definitions, includes and executes
relevant tests, addresses error and edge cases, has security and
merchant-isolation implications reviewed, updates documentation where
required, introduces no secrets or unexplained dependencies, and is
reviewable with limitations stated.

------------------------------------------------------------------------

**End of Document MI-CODE-016**
