# Testing Strategy

**Document ID:** MI-TEST-018\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence\
**Date:** 19 December 2026

------------------------------------------------------------------------

## 1. Purpose

Define the testing approach, test levels, coverage priorities, test
data, environments, release gates, and defect handling for the Merchant
Intelligence MVP.

The objective is not merely to demonstrate that screens load. The MVP
must produce correct financial summaries, protect merchant data, handle
incomplete datasets honestly, and remain usable when the AI dependency
fails.

## 2. Testing objectives

1.  Verify that implemented behaviour matches approved requirements and
    contracts.
2.  Verify financial calculations against deterministic expected
    results.
3.  Prove merchant data isolation across all relevant access paths.
4.  Verify dataset ingestion, validation, deduplication, and
    reconciliation.
5.  Verify API and frontend contracts.
6.  Evaluate LLM tool selection, groundedness, output validity, and safe
    failure.
7.  Verify core user journeys across supported viewport sizes.
8.  Detect regressions before the hackathon demonstration.

## 3. Scope

### In scope

-   Backend domain and analytics logic.
-   Database schema, constraints, migrations, and repository queries.
-   Dataset processing pipeline.
-   Application API.
-   Frontend components and user journeys.
-   AI orchestration, approved tools, Ollama adapter, and prompt
    behaviour.
-   Security, privacy, reliability, and basic performance.
-   Demo deployment smoke tests.

### Out of scope

-   Formal certification or production-scale penetration testing.
-   Verification of Paytm production systems or APIs that the team does
    not control.
-   Real-world accounting, tax, or audit certification.
-   Load testing at production scale unless separately agreed.

## 4. Testing principles

-   Test against approved specifications, not assumptions.
-   Test business rules at the lowest layer that owns them.
-   Prefer deterministic tests for financial logic.
-   Use synthetic or properly anonymised data.
-   Test failure paths as well as successful paths.
-   Keep test fixtures reproducible and version-controlled.
-   Never weaken security to make tests pass.
-   Do not treat an LLM's plausible wording as evidence of numerical
    correctness.
-   A test is passed only when it has actually run and its result has
    been inspected.

## 5. Test levels

  -----------------------------------------------------------------------
  Level                   Purpose                 Examples
  ----------------------- ----------------------- -----------------------
  Static checks           Catch structural and    Lint, formatting,
                          type issues             TypeScript checks

  Unit                    Verify isolated logic   Money calculations,
                                                  validators, period
                                                  boundaries

  Component               Verify UI behaviour     Forms, filters,
                                                  empty/error states

  API/integration         Verify component        Routes, services,
                          boundaries              repositories, database

  Contract                Verify request/response JSON schemas and API
                          compatibility           examples

  Security                Verify trust boundaries Cross-merchant access
                                                  denial

  AI evaluation           Verify model-mediated   Tool selection,
                          behaviour               groundedness, refusal

  End-to-end              Verify complete user    Dashboard through API
                          journeys                and database

  Smoke                   Verify deployed demo    Health, access, core
                          essentials              screens, assistant
                                                  availability
  -----------------------------------------------------------------------

## 6. Test environment and configuration

Maintain separate configuration for development, automated tests, and
demo execution.

The test environment should: - Use a dedicated test database or isolated
schema. - Use synthetic fixtures only. - Avoid production credentials
and endpoints. - Allow deterministic reset and reseeding. - Make
external dependencies explicit. - Support running core tests without an
internet connection where practical.

Ollama-dependent tests should be separated from deterministic backend
tests. Core financial and API tests must not require a running LLM.

## 7. Test data strategy

Create a small, deterministic synthetic dataset with at least two
merchants.

The dataset should include: - Successful transactions. - Failed and
pending transactions. - Refund and reversal examples according to the
approved status model. - Multiple dates and reporting periods. -
Multiple expense categories. - Manually entered expenses. - Empty
periods. - Duplicate source records. - Invalid records. - Missing
optional fields. - Different merchant records with deliberately similar
values.

Use known expected totals calculated independently from the
implementation under test. Do not generate expected values by calling
the same production calculation function being tested.

Keep fixtures aligned with the approved dataset specification and data
dictionary. Proposed statuses or amount conventions remain test
assumptions until the team approves them.

## 8. Unit testing

### 8.1 Financial calculations

Test: - Successful collection totals. - Refund and reversal treatment. -
Exclusion or treatment of failed and pending records. - Expense
totals. - Category aggregation. - Period comparisons. - Decimal
precision and rounding. - Zero baseline percentage changes. - Empty
periods and missing values. - Date inclusivity and timezone boundaries.

For every metric, expected results must follow an approved written
definition. If the definition is unresolved, mark the test as blocked
pending a decision rather than encoding a guess.

### 8.2 Validation

Test: - Required and optional fields. - Invalid amount values. -
Unsupported currency or precision, if constrained. - Invalid dates and
timestamps. - Unknown status/category values. - Malformed JSON. -
Boundary lengths and pagination parameters.

### 8.3 Domain behaviour

Test: - Expense creation rules. - Duplicate/idempotency behaviour. -
Period resolution. - Data availability states. - Error mapping. -
Provenance preservation.

## 9. Database and integration testing

Verify: - Migrations apply to a clean database. - Constraints reject
invalid records. - Foreign keys prevent orphan records. - Unique
constraints behave as intended. - Repository methods return only records
in the authorised merchant scope. - Aggregations use the approved metric
definitions. - Writes commit or roll back correctly. - Repeated imports
do not create unintended duplicates. - Reprocessing behaviour is
consistent with the import contract.

Include integration tests that attempt to access merchant B's records
while authenticated as merchant A. The expected result is denial or an
appropriately scoped empty/not-found response according to the API
security design; data must never leak.

## 10. Dataset pipeline testing

Test each processing stage independently and end to end:

1.  Source file/record loading.
2.  Schema and manifest validation.
3.  Field mapping.
4.  Type and timestamp normalisation.
5.  Amount and currency validation.
6.  Status mapping.
7.  Merchant mapping.
8.  Duplicate detection.
9.  Persistence.
10. Reconciliation and rejection reporting.

Required scenarios: - Valid dataset. - Missing required column. -
Unexpected column. - Invalid amount. - Invalid timestamp. - Unknown
status. - Unknown merchant mapping. - Duplicate transaction. - Partially
invalid batch. - Repeated import. - Empty file. - File with no valid
records.

Verify that rejected records are reported safely and that the pipeline
does not silently discard material data-quality problems.

## 11. API and contract testing

For every implemented endpoint, verify: - HTTP method and path. -
Authentication requirements. - Merchant scope. - Query and body
validation. - Response schema. - Status codes. - Error schema. -
Pagination and sorting semantics. - Date/time and currency
representation.

Validate examples and runtime responses against `MI-JSON-012` and
`MI-API-013`. Update tests when an approved contract changes.

Do not write tests for endpoints that have not been implemented as if
they already exist. Mark conditional endpoints clearly.

## 12. Frontend testing

### Component tests

Verify: - Period selector behaviour. - Filter and sorting
interactions. - Expense form validation. - Duplicate-submit
prevention. - Success confirmation only after API success. - Error
message visibility. - Loading and empty states. - Partial-data
presentation. - Provenance labels. - Accessible labels and keyboard
interaction.

### End-to-end journeys

At minimum, automate or manually verify: 1. Enter the demo session. 2.
View the dashboard for a selected period. 3. Open and filter
transactions. 4. View recorded expenses. 5. Add an expense. 6. View
expense category breakdown. 7. Compare periods. 8. Ask a supported AI
question. 9. Submit an unsupported question and observe safe handling.
10. Verify that the AI service being unavailable does not break non-AI
screens.

Use the user journeys document as the source for detailed preconditions
and acceptance criteria.

## 13. AI and LLM evaluation

AI evaluation is separate from deterministic financial testing.

Test dimensions: - Intent classification. - Tool selection. - Tool
argument correctness. - Clarification when required information is
missing. - Unsupported request handling. - Tool output schema
validity. - Preservation of backend-provided financial values. -
Groundedness in returned tool data. - No fabricated transaction or
business facts. - Prompt-injection resistance. - Merchant isolation. -
Behaviour when Ollama is unavailable or times out.

For numerical questions, compare the displayed answer with the
deterministic tool result. The LLM must not change the value.

Maintain a versioned evaluation set with expected tool, arguments, data
scope, response constraints, and severity for failures. Re-run it after
prompt, model, tool, or orchestration changes.

Do not set arbitrary pass thresholds without team approval.
Cross-merchant data leakage must have zero tolerance.

## 14. Security and privacy testing

Verify: - Unauthenticated requests cannot access protected data. -
Merchant A cannot read or modify merchant B's records. - Client-supplied
merchant IDs cannot override server identity. - Tool calls use the
authenticated merchant context. - Invalid and malicious input is
validated. - SQL injection attempts are safely handled by parameterised
access. - Secrets are absent from source, logs, and frontend bundles. -
Error responses do not expose stack traces or internal details. - Logs
do not unnecessarily expose personal or transaction data. - Model output
is safely rendered and cannot inject executable markup. - Imported
descriptions and user prompts are treated as untrusted input.

## 15. Reliability and performance testing

For the hackathon MVP, focus on basic responsiveness and predictable
failure handling.

Measure: - Dashboard API response time. - Transaction list response
time. - Expense creation response time. - Analytics endpoint response
time. - AI response time, separately from non-AI endpoints. - Error rate
during repeated demo journeys.

Test: - Database unavailable. - Ollama unavailable. - Ollama timeout. -
Invalid model output. - Empty or malformed dataset. - API timeout. -
Repeated expense submission. - Browser refresh during navigation.

Agree numeric performance targets after the deployment environment and
hardware are known. Do not claim production-scale capacity from a small
demo test.

## 16. Regression strategy

Maintain a regression suite covering: - Core financial calculations. -
Merchant isolation. - Dataset import idempotency. - API contracts. -
Expense creation. - Dashboard and period filters. - AI tool execution
and output validation. - Critical UI states.

Run relevant tests for each change and the broader suite before a
release candidate. Prompt/model changes must trigger AI evaluation
regression.

## 17. Defect severity and handling

  -----------------------------------------------------------------------
  Severity                Definition              Release treatment
  ----------------------- ----------------------- -----------------------
  Critical                Cross-merchant data     Block release
                          exposure, materially    
                          incorrect financial     
                          output, credential      
                          leakage, or unsafe      
                          write                   

  High                    Core journey broken,    Block release until
                          incorrect metric, data  fixed or explicitly
                          loss, or major contract descoped
                          failure                 

  Medium                  Important feature       Team review and
                          degraded with a viable  documented decision
                          workaround              

  Low                     Cosmetic or minor       May be deferred with
                          usability issue         owner
  -----------------------------------------------------------------------

Every defect should include reproduction steps, expected behaviour,
actual behaviour, environment, relevant logs or screenshots with
sensitive data removed, severity, and verification after the fix.

## 18. Release gates

A demo candidate must satisfy:

-   [ ] Core dashboard, transaction, expense, and analytics journeys
    pass.
-   [ ] Financial calculations match independently prepared expected
    results.
-   [ ] Merchant isolation tests pass with no cross-merchant leakage.
-   [ ] Dataset validation and duplicate handling behave as specified.
-   [ ] API responses match approved contracts.
-   [ ] AI assistant uses only approved tools.
-   [ ] AI does not alter backend financial values.
-   [ ] Unsupported and unavailable states are safe and clear.
-   [ ] Non-AI functionality works when Ollama is unavailable.
-   [ ] No critical or unresolved high-severity defect remains.
-   [ ] Demo configuration contains no production secrets.
-   [ ] The team has verified the deployed build with smoke tests.

## 19. Test execution report

For each test run, record: - Build/commit identifier. - Date and
environment. - Dataset/fixture version. - Commands or test suite
executed. - Passed, failed, skipped, and blocked counts. - Defect
references. - Relevant configuration and model version for AI tests. -
Known limitations. - Reviewer or responsible team member.

Do not report skipped or blocked tests as passed.

## 20. Open decisions

The following remain to be confirmed: actual test framework commands
(the repository currently uses pytest), supported browsers and viewport
matrix, authentication test strategy, Ollama model/version and hardware,
performance targets, and demo environment. Transaction event semantics,
P0 INR precision, Asia/Kolkata periods, and the P0 analytics metric
catalogue are approved in MI-D001, MI-D002, and MI-D006. Real-source
status, type, and timestamp mappings remain open until a source is
inspected and approved.

## 21. Definition of done

Testing is complete for a release candidate when: - Required test levels
for implemented features have run. - Financial results match
independently prepared expected values. - Merchant isolation is
verified. - Contracts and data pipeline behaviour are verified. - Core
user journeys pass. - AI evaluation has been run for the deployed
prompt/model configuration. - Critical and high-severity defects are
resolved or the feature is removed from scope. - Test evidence and known
limitations are recorded. - Release gates are reviewed by the team.

------------------------------------------------------------------------

**End of Document MI-TEST-018**
