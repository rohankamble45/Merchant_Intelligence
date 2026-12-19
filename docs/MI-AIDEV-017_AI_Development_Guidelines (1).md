# AI Development Guidelines

**Document ID:** MI-AIDEV-017\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence\
**Date:** 19 December 2026

------------------------------------------------------------------------

## 1. Purpose

Define how the team should use AI coding assistants and the product's
own LLM capability during development. The goal is to increase
implementation speed without sacrificing correctness, security,
traceability, or architectural consistency.

This document governs AI-assisted software development. Runtime
assistant behaviour is governed by the LLM architecture, prompt
specification, AI tool definitions, evaluation specification, JSON
contracts, and API specification.

## 2. Core rule

**AI is an implementation assistant, not the source of truth.**

The approved product requirements, technical specifications, source
code, API contracts, data definitions, and explicit team decisions take
precedence over an AI-generated suggestion.

An AI tool must not silently: - Invent requirements, fields, endpoints,
data, categories, or business rules. - Change the architecture or
technology stack. - Change financial formulas or status handling. -
Weaken authentication or merchant isolation. - Add unapproved
integrations. - Claim that code or tests work without executing and
inspecting them.

## 3. Source-of-truth hierarchy

When instructions or information conflict, use this order:

1.  Explicit, recent decision approved by the project team.
2.  Approved product and technical documents.
3.  Existing implementation and tests, where they do not conflict with
    approved requirements.
4.  Official documentation for the actual libraries and versions used.
5.  AI-generated suggestions, examples, and assumptions.

If a conflict cannot be resolved from these sources, stop and ask the
team. Do not choose whichever option is easiest to code.

## 4. Required context before implementation

Before making a change, the AI coding assistant must:

1.  Inspect the repository and identify the relevant modules.
2.  Read the requirement and the technical documents that govern the
    change.
3.  Identify the API, JSON, database, and data-processing contracts
    involved.
4.  Check existing implementation patterns and tests.
5.  List unresolved decisions or conflicts that affect correctness.
6.  Propose a small implementation plan before broad or cross-module
    changes.

The assistant should not load every project document for a trivial
change. It should load the documents relevant to the affected boundary.

## 5. Development workflow

Use this sequence for each meaningful feature:

### Step 1 --- Understand

-   Identify the user problem and acceptance criteria.
-   Identify affected frontend, backend, database, data, and AI
    components.
-   Identify trust boundaries and financial implications.

### Step 2 --- Plan

-   State the files or modules expected to change.
-   State the contracts and existing functions to reuse.
-   Identify migrations, configuration, and dependencies.
-   Identify tests required.
-   Surface assumptions before implementation.

### Step 3 --- Implement

-   Make the smallest coherent change.
-   Follow existing repository conventions.
-   Keep business logic out of UI components and route handlers.
-   Reuse approved contracts and services.
-   Avoid unrelated refactoring.

### Step 4 --- Verify

-   Run relevant formatting, linting, type checks, and tests that are
    available.
-   Inspect failures rather than suppressing them.
-   Test edge cases and failure paths.
-   Check for accidental secrets, unrelated files, and contract drift.

### Step 5 --- Report

Provide: - Summary of behaviour implemented. - Files changed. -
Contracts or schemas affected. - Tests and commands actually run. - Test
results, including failures. - Assumptions and unresolved decisions. -
Known limitations.

## 6. Project-specific non-negotiable constraints

### 6.1 Financial correctness

-   Use `Decimal` for Python financial calculations.
-   Use PostgreSQL `NUMERIC`/`DECIMAL` for persisted monetary values.
-   Preserve decimal strings in JSON contracts where specified.
-   Do not use JavaScript floating-point arithmetic for authoritative
    money calculations.
-   Backend domain services own financial calculations.
-   The LLM may explain results but must not calculate or alter
    financial values.
-   Never call collections less recorded expenses actual profit.
-   Do not invent refund, reversal, pending, or failed transaction
    treatment.

### 6.2 Merchant data isolation

-   Resolve merchant identity from authenticated server-side context.
-   Apply merchant scope to every database read, write, aggregation,
    export, and AI tool execution.
-   Never trust a browser-supplied merchant ID as proof of access.
-   Add negative tests that attempt cross-merchant access.
-   Do not use a global or unscoped query as a shortcut.

### 6.3 Data provenance

Keep these concepts distinct: - Payment transaction records. -
Merchant-entered expenses. - Backend-derived analytics. - Forecasts or
estimates. - Missing or unavailable data.

Do not fill gaps with fabricated values. Do not treat missing records as
zero unless an approved metric definition explicitly says so.

### 6.4 LLM boundaries

-   The browser calls the application backend, not Ollama directly.
-   The backend uses a controlled Ollama adapter.
-   The LLM can select only approved tools exposed through a validated
    registry.
-   No unrestricted SQL generation or execution.
-   Validate tool arguments and model responses.
-   The backend controls identity, authorisation, data retrieval, and
    calculations.
-   If the model is unavailable, core non-AI features must continue to
    work.

### 6.5 Integration boundaries

-   Do not assume Paytm production APIs, credentials, data feeds, or
    permissions exist.
-   Do not invent integrations with other UPI applications, banks, or
    accounting systems.
-   Use synthetic or properly anonymised data for the demo unless
    authorised real data is explicitly supplied.
-   Clearly label demo-only behaviour.

## 7. Prompting standards for AI coding tools

A useful implementation prompt should include:

1.  **Task:** One specific change.
2.  **Context:** Relevant feature and current repository location.
3.  **Authoritative references:** Exact documents or contracts to
    follow.
4.  **Constraints:** What must not change.
5.  **Acceptance criteria:** Observable expected behaviour.
6.  **Verification:** Tests and checks to run.
7.  **Reporting:** Required summary of changes and results.

### Reusable implementation prompt

``` text
You are contributing to the Paytm Merchant Intelligence MVP.

TASK
[Describe one specific feature or bug fix.]

FIRST inspect the existing repository and relevant tests.
Read the project documents governing this change, especially the
applicable API, JSON, database, data, architecture, and UX contracts.

SOURCE OF TRUTH
Follow approved project documents and explicit team decisions.
Do not invent fields, endpoints, enums, formulas, integrations,
authentication behaviour, or data-source capabilities.

CONSTRAINTS
- Preserve the modular-monolith architecture.
- Keep financial calculations in backend domain services.
- Use Decimal for financial arithmetic.
- Enforce merchant scope on the server.
- Do not allow arbitrary LLM SQL execution.
- Do not silently change existing contracts.
- Do not add dependencies without explaining the need.

ACCEPTANCE CRITERIA
[List measurable expected outcomes.]

IMPLEMENTATION
Propose a short plan, then make the smallest coherent change.
Do not refactor unrelated modules.

VERIFICATION
Run relevant tests, type checks, and lint/format checks available
in the repository. Do not claim a check passed unless it ran.

FINAL REPORT
List files changed, behaviour implemented, contracts affected,
commands run, actual results, assumptions, and unresolved issues.

If a required decision is missing or documents conflict, stop and
report the exact question instead of guessing.
```

## 8. Safe use cases for AI coding assistants

Appropriate tasks include: - Explaining unfamiliar code and repository
structure. - Drafting implementation plans. - Generating boilerplate
that follows an existing pattern. - Creating unit tests from approved
acceptance criteria. - Reviewing code for edge cases and potential
defects. - Refactoring small modules while preserving behaviour. -
Drafting documentation from verified implementation. - Explaining errors
and proposing diagnostic steps. - Generating synthetic test fixtures
that follow the approved schema.

AI-generated code must still be reviewed and tested.

## 9. High-risk tasks requiring additional review

Require explicit human review before accepting AI-generated changes
involving: - Financial formulas or status inclusion/exclusion. -
Merchant authentication and authorisation. - Database migrations and
data deletion. - Dataset mapping and duplicate detection. - Refund and
reversal processing. - AI tool permissions and tool dispatch. - Prompt
or model changes that affect answer behaviour. - Logging of transaction
or customer information. - New external integrations or dependencies. -
Deployment secrets and environment configuration.

For these changes, inspect the full diff and relevant tests, not just
the AI summary.

## 10. Prohibited shortcuts

Do not: - Generate a large application in one prompt and accept it
without review. - Replace real API integration with hardcoded success
responses. - Use mock data in production paths without a clear demo
boundary. - Suppress failing tests to achieve a green result. - Disable
type checking or validation to make code compile. - Catch all exceptions
and return empty data. - Hardcode merchant identity into general
business logic. - Put credentials in source code or frontend bundles. -
Allow an LLM to construct and execute arbitrary SQL. - Claim security,
correctness, or production readiness based only on code generation.

## 11. Testing and verification expectations

For each change, choose tests based on the affected risk:

  -----------------------------------------------------------------------
  Change type                         Minimum verification
  ----------------------------------- -----------------------------------
  Pure utility                        Unit tests and edge cases

  Financial calculation               Decimal, boundary, status, period,
                                      and reconciliation tests

  API endpoint                        Request validation, response
                                      contract, errors, and authorisation
                                      tests

  Database change                     Migration up/down strategy where
                                      supported, constraints, and
                                      integration tests

  Merchant-scoped query               Positive and cross-merchant denial
                                      tests

  Dataset pipeline                    Valid, invalid, duplicate, and
                                      reconciliation fixtures

  AI tool                             Argument validation, schema
                                      validation, tenant scope, and
                                      failure tests

  Prompt/model behaviour              Versioned evaluation set and
                                      regression review

  Frontend interaction                Component tests, UI states, and
                                      responsive checks

  End-to-end flow                     Relevant merchant journey from UI
                                      to persisted/backend result
  -----------------------------------------------------------------------

If a test cannot be run in the current environment, state that clearly
and identify what remains unverified.

## 12. Code review checklist for AI-generated changes

-   [ ] The change maps to an approved requirement.
-   [ ] Relevant project documents were consulted.
-   [ ] No fields, endpoints, enums, or formulas were invented.
-   [ ] Existing contracts remain compatible or changes were approved.
-   [ ] Financial arithmetic uses approved deterministic backend logic.
-   [ ] Merchant identity is enforced server-side.
-   [ ] Untrusted inputs and model outputs are validated.
-   [ ] Error, empty, partial, and dependency-failure states are
    handled.
-   [ ] Tests cover relevant success and failure cases.
-   [ ] No secrets or unnecessary personal data are exposed.
-   [ ] Dependencies and architecture changes are justified.
-   [ ] Documentation is updated where necessary.
-   [ ] The final report accurately describes tests actually run.

## 13. Runtime AI development versus product AI

Keep two different AI responsibilities separate:

**AI coding assistant** - Helps developers write, understand, test, and
review source code. - Has no authority to redefine product
requirements. - Must not be given secrets or unnecessary real merchant
data.

**Merchant-facing AI assistant** - Runs as a product capability behind
the application backend. - Uses approved analytics tools and validated
data. - Must follow the prompt, tool, evaluation, and security
specifications. - Must not be treated as a developer or database
administrator.

Do not reuse the merchant-facing system prompt as the coding assistant's
instructions.

## 14. Security and privacy when using AI development tools

-   Use synthetic or anonymised data in prompts and examples.
-   Never paste credentials, tokens, private keys, or production secrets
    into an AI tool.
-   Do not upload real merchant transaction records unless the team has
    confirmed authorisation and the tool's data-handling policy.
-   Minimise source context shared with external AI services.
-   Review generated dependencies and code for insecure patterns.
-   Treat generated code, shell commands, and configuration as untrusted
    until reviewed.
-   Do not let an AI agent run destructive commands or modify production
    systems without explicit human approval.

## 15. Definition of done

An AI-assisted change is complete only when: - The requirement and
relevant contracts are understood. - The implementation is consistent
with the approved architecture. - The diff has been reviewed by a
human. - Relevant tests and checks have actually been run, or
limitations are stated. - Financial and tenant-isolation risks are
addressed. - Documentation is updated where required. - The final report
accurately lists changes, verification, and unresolved issues.

------------------------------------------------------------------------

**End of Document MI-AIDEV-017**
