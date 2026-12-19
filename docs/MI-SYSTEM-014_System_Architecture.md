# System Architecture

**Document ID:** MI-SYSTEM-014\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence\
**Team:** Finvision\
**Owners:** Rohan K, Sheetal Pawar\
**Date:** 19 December 2026\
**Dependencies:** PRD, MVP Scope Definition, User Journeys, Dataset
Specification, Data Dictionary, Database Design, Data Processing
Pipeline, LLM Architecture, Prompt Specification, AI Tool Definitions,
AI Evaluation Specification, JSON Schema Specification, API
Specification

------------------------------------------------------------------------

## 1. Purpose

This document defines the proposed end-to-end technical architecture for
the Merchant Intelligence MVP.

It describes: - system components and their responsibilities; - how data
flows through ingestion, storage, analytics, APIs, and the AI
assistant; - how the frontend, backend, PostgreSQL, and local Ollama
runtime interact; - security and merchant-isolation boundaries; -
deployment topology for the hackathon demo; - failure handling,
observability, and testing boundaries; and - architectural decisions and
unresolved dependencies.

The target is a reliable, demonstrable MVP. The architecture
deliberately favours a modular monolith over distributed services
because the team needs to build and validate the complete product
quickly without adding unnecessary operational complexity.

## 2. Architecture goals

### 2.1 Product goals

-   Give a merchant a clear view of payment collections and
    application-recorded expenses.
-   Support transaction browsing, manual expense entry, and basic period
    analytics.
-   Let a merchant ask bounded natural-language questions about approved
    backend analytics.
-   Clearly distinguish source data, merchant-entered records, derived
    metrics, and estimates.

### 2.2 Engineering goals

-   Keep financial calculations deterministic and testable.
-   Enforce merchant-level data isolation in backend services and
    database queries.
-   Keep the LLM replaceable behind an adapter.
-   Use explicit JSON contracts between layers.
-   Support local development and a controlled hackathon demonstration.
-   Keep deployment and debugging manageable for a small team.

### 2.3 Non-goals

-   Production-scale microservices.
-   Direct access to Paytm production systems without approved
    credentials and integration access.
-   Automatic visibility into other UPI applications, bank balances, or
    unrecorded cash.
-   General-purpose autonomous agents or unrestricted SQL generation.
-   Custom model training or fine-tuning for the MVP.
-   Production-grade multi-region infrastructure.

## 3. Proposed technology stack

The following stack is a working proposal, not a substitute for team
confirmation.

  -----------------------------------------------------------------------
  Layer                   Proposed technology     Responsibility
  ----------------------- ----------------------- -----------------------
  Frontend                React + TypeScript      Merchant-facing web
                                                  application

  Styling                 Tailwind CSS            UI styling and
                                                  responsive layout

  Charts                  Recharts or equivalent  Dashboard and category
                                                  visualisations

  Backend API             Python + FastAPI        HTTP endpoints,
                                                  validation,
                                                  orchestration

  Data validation         Explicit schema/model   Request, response, and
                          validation library      tool contract
                                                  validation

  Database                PostgreSQL              Merchant, transaction,
                                                  category, and expense
                                                  storage

  ORM / migrations        SQLAlchemy + Alembic    Database access and
                                                  schema evolution

  LLM runtime             Ollama, local           Local model inference

  Testing                 Pytest + frontend test  Unit, integration,
                          tooling + Playwright    contract, and browser
                                                  tests

  Packaging               Docker / Docker         Repeatable local
                          Compose, if suitable    services

  Version control         Git + GitHub            Source control and
                                                  collaboration
  -----------------------------------------------------------------------

Before implementation, confirm actual library versions, Ollama model
availability, hardware compatibility, and team familiarity. Do not let
AI coding tools choose incompatible versions independently.

## 4. High-level architecture

`<text color="secondary" size="xs">`{=html}Conceptual architecture ---
deployment and exact module boundaries are subject to implementation
approval.`</text>`{=html}

``` text
                  MERCHANT
                     |
                     v
          React + TypeScript Web App
                     |
                HTTPS / HTTP
                     |
                     v
             FastAPI Application
                     |
       +-------------+----------------+
       |             |                |
       v             v                v
 Authentication   Application      Assistant
 & Context        Services          Orchestrator
       |             |                |
       |       +-----+------+         |
       |       |            |         |
       |       v            v         v
       |   Transaction   Analytics  Approved Tool
       |    Service      Service    Registry
       |       |            |         |
       +-------+------------+---------+
                    |
                    v
                PostgreSQL
                    ^
                    |
             Data Import Pipeline
                    ^
                    |
          Approved / Synthetic Dataset

Assistant Orchestrator
        |
        +----> Approved backend analytics tools
        |
        v
  Ollama Model Runtime
        |
        v
  Validated assistant response
        |
        v
     FastAPI
        |
        v
  React Web Application
```

The diagram is logical. It does not imply that each box must be a
separately deployed service. For the MVP, these modules should run
inside one backend application process where practical.

## 5. Component responsibilities

### 5.1 Frontend application

Responsibilities: - render dashboard, transactions, expense entry,
expense history, and assistant screens; - collect user input and perform
basic client-side validation; - call backend endpoints using the
approved API contracts; - display loading, empty, success, and error
states; - render currency values using backend-returned values and
currency metadata; - label payment-source data, merchant-entered data,
and estimates clearly; - avoid performing authoritative financial
calculations.

The frontend must not: - decide merchant authorization; - query the
database directly; - call Ollama directly; - calculate authoritative
collections, expenses, or comparisons; - store secrets or database
credentials.

### 5.2 API layer

Responsibilities: - expose the versioned HTTP API; - authenticate
requests using the selected demo mechanism; - derive trusted merchant
context; - validate request parameters and bodies; - delegate work to
application services; - serialize responses using approved schemas; -
map known errors to safe HTTP responses; - attach request IDs for
traceability.

Keep route handlers thin. Business logic belongs in services.

### 5.3 Authentication and merchant context

Responsibilities: - establish the authenticated user/session; - resolve
the merchant associated with the session; - provide trusted merchant
context to application services; - deny unauthenticated or unauthorized
access.

The demo authentication method remains undecided. It should be isolated
behind a dependency so it can be changed without rewriting business
logic.

A demo login or fixed demo session is not permission to skip
merchant-scoping checks. Include at least two merchant fixtures for
isolation testing.

### 5.4 Application services

Proposed modules:

  -----------------------------------------------------------------------
  Module                              Responsibility
  ----------------------------------- -----------------------------------
  Merchant service                    Merchant profile and current
                                      merchant context

  Transaction service                 Transaction listing and detail
                                      retrieval

  Expense service                     Expense creation and listing

  Category service                    Approved expense categories

  Analytics service                   Deterministic financial summaries
                                      and comparisons

  Assistant service                   Question handling, tool
                                      orchestration, and response
                                      validation

  Import service                      Dataset parsing, validation, and
                                      database loading
  -----------------------------------------------------------------------

Services should accept trusted context and explicit parameters. They
should not depend on hidden global merchant state.

### 5.5 Analytics service

The analytics service is the authoritative computation layer.

Responsibilities: - resolve reporting periods; - apply approved
transaction status and refund rules; - aggregate payment-source
transactions; - aggregate merchant-entered expenses; - compute category
breakdowns; - compare approved metrics across periods; - return
structured values with provenance and data status.

Financial calculations must: - use decimal-safe arithmetic; - follow
approved business definitions; - be covered by unit tests; - distinguish
no records from a valid zero; - return resolved periods and currency; -
avoid presenting incomplete data as actual profit.

The LLM and frontend consume analytics results; neither replaces this
service.

### 5.6 Assistant orchestrator

Responsibilities: 1. receive the merchant question and trusted merchant
context; 2. prepare the approved prompt and bounded conversation
context; 3. make the model available to propose an intent/tool call or
response; 4. validate the proposed tool against an allowlist; 5.
validate arguments against the tool schema; 6. execute the backend
analytics function using trusted merchant context; 7. validate the tool
result; 8. provide the permitted result to the model for explanation; 9.
validate the final response; 10. return a structured response or safe
failure.

The orchestrator must not expose unrestricted database access to the
model.

### 5.7 Tool registry

The registry contains only approved backend functions from
`MI-TOOL-010`.

Proposed tools: - `get_period_summary` - `get_expense_summary` -
`get_expense_breakdown` - `compare_periods` -
`get_operating_surplus_estimate` --- conditional on approved formula -
`get_cash_activity_summary` --- conditional on explicit cash records

The registry owns: - tool name; - description; - input schema; -
execution function; - authorization requirements; - result schema; -
timeout and error behaviour.

A model-generated tool name is untrusted input. Reject any tool that is
not registered.

### 5.8 Ollama runtime

Responsibilities: - load and serve the selected local model; - receive
bounded prompts and approved tool results; - generate tool proposals or
natural-language explanations, depending on the chosen model integration
pattern.

Ollama is a model runtime, not the business logic layer.

The team must benchmark the selected model on the actual demo machine.
Model name, version, quantization, memory requirements, context
settings, and latency are unresolved until tested.

### 5.9 PostgreSQL

Responsibilities: - persist merchants; - persist imported
transactions; - persist expense categories; - persist merchant-entered
expenses; - optionally persist dataset import metadata and conversation
history if approved.

Database access must be mediated by backend repositories/services. Never
expose database credentials to the browser or model.

## 6. Data architecture and provenance

The application must preserve the distinction between different kinds of
information.

  -----------------------------------------------------------------------
  Data type               Origin                  Trust/meaning
  ----------------------- ----------------------- -----------------------
  Payment transaction     Approved source dataset Evidence of recorded
                          or authorised           payment activity
                          integration             

  Manual expense          Merchant input          Expense recorded in
                                                  this application

  Derived metric          Backend analytics       Deterministic result
                                                  based on included
                                                  records

  Estimate                Approved estimation     Not equivalent to
                          logic                   audited profit or
                                                  complete cash position

  Synthetic fixture       Team-created test/demo  Demonstration data, not
                          data                    a real merchant record
  -----------------------------------------------------------------------

Do not imply live Paytm integration unless a real, authorised
integration has been implemented and verified.

### 6.1 Data import flow

``` text
Dataset file / approved source
          |
          v
      File reader
          |
          v
     Schema validation
          |
          v
    Field normalisation
          |
          v
    Business validation
          |
          v
    Duplicate detection
          |
          v
    Merchant mapping
          |
          v
      PostgreSQL
          |
          v
    Reconciliation report
```

Import behaviour must follow `MI-PIPE-007`. Source-specific formats,
status mappings, timestamp semantics, and duplicate keys must not be
guessed.

### 6.2 Runtime read flow

``` text
Authenticated request
       |
       v
Trusted merchant context
       |
       v
Application service
       |
       v
Merchant-scoped database query
       |
       v
Analytics / resource result
       |
       v
Validated JSON response
```

Every merchant-owned query must be scoped by trusted merchant context.

## 7. AI request and response flow

Example: merchant asks, "How much did I collect this month?"

``` text
1. Frontend sends assistant message
2. API authenticates request
3. Backend derives merchant context
4. Assistant orchestrator builds bounded prompt
5. Ollama proposes approved analytics tool and arguments
6. Backend validates tool name and arguments
7. Backend executes analytics for authenticated merchant
8. Backend validates tool result
9. Ollama explains the returned result
10. Backend validates response structure and factual values
11. API returns response to frontend
12. Frontend displays answer and provenance
```

Critical invariants: - The merchant identity comes from server-side
authentication context. - The model cannot choose a merchant identity. -
The model cannot execute arbitrary SQL. - The backend calculates all
financial values. - The final response must not invent or alter
values. - Missing data and tool errors must remain explicit. -
Transaction descriptions and merchant-entered text are untrusted data.

## 8. Module and repository structure

Proposed backend structure:

``` text
backend/
  app/
    main.py
    api/
      routes/
        health.py
        me.py
        dashboard.py
        transactions.py
        expenses.py
        analytics.py
        assistant.py
      dependencies/
        auth.py
        database.py
    core/
      config.py
      errors.py
      logging.py
    schemas/
      common.py
      transaction.py
      expense.py
      analytics.py
      assistant.py
    models/
      merchant.py
      transaction.py
      expense.py
      expense_category.py
    repositories/
      merchant_repository.py
      transaction_repository.py
      expense_repository.py
    services/
      transaction_service.py
      expense_service.py
      category_service.py
      analytics_service.py
      assistant_service.py
    ai/
      ollama_client.py
      prompt_builder.py
      tool_registry.py
      tool_dispatcher.py
      response_validator.py
    ingestion/
      reader.py
      parser.py
      normalizer.py
      validator.py
      importer.py
  migrations/
  tests/
    unit/
    integration/
    contract/
    security/
```

Proposed frontend structure:

``` text
frontend/
  src/
    app/
    components/
    features/
      dashboard/
      transactions/
      expenses/
      assistant/
    services/
      api_client.ts
    types/
    hooks/
    utils/
    tests/
```

This is a starting structure. Do not create empty abstractions or
excessive layers without an actual use case. Keep module names and
contracts consistent with the implementation.

## 9. Deployment architecture

### 9.1 Local development

Proposed local topology:

``` text
Browser
  |
  v
Frontend development server
  |
  v
FastAPI backend
  |                 \
  v                  v
PostgreSQL          Ollama
```

The exact ports, hostnames, and commands must be set in implementation
configuration, not guessed from this document.

### 9.2 Hackathon demo

Preferred MVP deployment characteristics: - one controlled demo machine
or approved host; - frontend and backend deployed with a repeatable
procedure; - PostgreSQL populated with a known synthetic dataset; -
Ollama model downloaded and verified before the demo; - no dependency on
unverified Paytm production APIs; - a fallback scripted/demo path if
local model inference becomes unavailable, clearly labelled as a
fallback and not misrepresented as live AI.

If services are containerized, ensure the Ollama model files and
database data are persisted appropriately. Confirm hardware and model
compatibility before finalizing the deployment topology.

### 9.3 Configuration and secrets

Configuration should be supplied through environment-specific
configuration, not hardcoded in source.

Examples of configuration categories: - database connection settings; -
API environment and allowed origins; - authentication configuration; -
Ollama base URL and model identifier; - model timeout and generation
settings; - logging level; - dataset location and import options.

Never commit credentials, private tokens, or production data. Provide a
safe example configuration file with placeholder values only.

## 10. Security architecture

### 10.1 Trust boundaries

Treat these as untrusted: - browser request fields; - user-entered
assistant messages; - transaction descriptions; - merchant-entered
expense descriptions; - model-generated tool names and arguments; -
model-generated final text; - imported source files until validated.

Treat these as trusted only after server-side validation and
authorization: - authenticated merchant context; - validated database
records; - approved analytics tool results; - approved configuration and
registered tool definitions.

### 10.2 Required controls

-   Authentication on protected endpoints.
-   Server-side merchant scoping on every merchant-owned read/write.
-   Request and response schema validation.
-   Tool allowlisting and argument validation.
-   No arbitrary SQL or arbitrary network access from the model.
-   Secrets kept out of frontend and logs.
-   Safe error responses.
-   Request-size, rate, and timeout controls.
-   Dependency and input validation.
-   Tests for cross-merchant access attempts.

Database row-level security may be considered, but it is not a
substitute for correct application-level authorization. If enabled, it
must be configured and tested correctly for connection pooling and
session context.

## 11. Reliability and failure handling

  -----------------------------------------------------------------------
  Failure                             Required behaviour
  ----------------------------------- -----------------------------------
  PostgreSQL unavailable              Return a safe service-unavailable
                                      response; do not fabricate data

  Ollama unavailable                  Return a clear AI-unavailable
                                      response; core dashboard functions
                                      should remain usable if their
                                      dependencies are healthy

  Model timeout                       Stop waiting within the configured
                                      limit and return a safe failure

  Invalid model tool proposal         Reject it; do not execute

  Invalid tool arguments              Reject and return a controlled
                                      assistant error or clarification

  Analytics tool failure              Do not ask the model to invent a
                                      replacement value

  Empty dataset                       Return explicit empty/no-records
                                      states

  Invalid imported row                Reject or quarantine according to
                                      import policy and report the reason

  Malformed model output              Validate, apply only an approved
                                      bounded retry if configured,
                                      otherwise fail safely
  -----------------------------------------------------------------------

The dashboard and expense-management flows should not require the LLM to
be available.

## 12. Observability

Capture enough information to debug the demo without collecting
unnecessary sensitive data.

Recommended request-level fields: - request ID; - endpoint or
operation; - duration; - outcome/error code; - model identifier for AI
calls; - prompt version; - tool name and validated argument metadata; -
tool duration and outcome; - response validation outcome.

Do not log secrets, credentials, unnecessary customer identifiers, or
full sensitive transaction payloads. Define retention and access rules.

## 13. Performance considerations

The team must measure, not assume: - dashboard response latency; -
transaction-list latency; - expense-write latency; - analytics query
latency; - Ollama model warm and cold response latency; - assistant
end-to-end latency; - memory and CPU/GPU use under the expected demo
workload.

Potential optimisations after measurement: - database indexes on
merchant and time filters; - bounded result sets; - caching only where
freshness and merchant isolation are preserved; - smaller or quantized
model if it meets quality requirements; - shorter prompts and bounded
conversation context; - avoiding unnecessary LLM calls for deterministic
dashboard queries.

Do not introduce caching or background infrastructure before there is a
measured need.

## 14. Testing architecture

  -----------------------------------------------------------------------
  Test layer                          What it validates
  ----------------------------------- -----------------------------------
  Unit                                Business rules, period resolution,
                                      calculations, parsers, validators

  Repository/integration              Database persistence and
                                      merchant-scoped queries

  API contract                        Request/response schema and HTTP
                                      behaviour

  AI tool contract                    Tool registry, argument validation,
                                      result validation

  AI evaluation                       Tool selection, groundedness,
                                      unsupported requests, response
                                      quality

  Security                            Authentication, authorization,
                                      cross-merchant isolation, injection
                                      handling

  End-to-end                          Main merchant journeys across
                                      browser and backend

  Deployment smoke test               Database, API, frontend, and Ollama
                                      readiness
  -----------------------------------------------------------------------

Financial calculation tests must use deterministic expected values. AI
evaluation must compare generated explanations to trusted backend
results, not use the model as the source of truth.

## 15. Architectural decisions and open questions

1.  Confirm the final frontend and backend framework versions.
2.  Confirm PostgreSQL deployment method for the demo.
3.  Select the authentication/demo-session mechanism.
4.  Select Ollama model, exact version/tag, and runtime settings.
5.  Benchmark the model on the actual demo hardware.
6.  Confirm whether frontend and backend run on one host.
7.  Decide whether conversation history is persisted.
8.  Decide whether dataset imports are performed through a UI, CLI, or
    controlled script.
9.  Confirm whether the demo uses only synthetic data or an authorised
    anonymised dataset.
10. Confirm whether operating-surplus and cash-activity tools are
    included.
11. Confirm API envelope and versioning conventions.
12. Decide whether database row-level security is needed in addition to
    application-level scoping.
13. Define logging retention and access policy.
14. Define the demo fallback behaviour if Ollama is unavailable.

## 16. Definition of done

The architecture is ready for implementation when: - Every MVP feature
maps to a frontend, API, service, and data responsibility. - The data
flow from dataset to database to analytics to UI is understood. - The AI
tool flow is bounded and uses backend-computed results. - Merchant
identity and data isolation are enforced server-side. - The chosen model
is verified on target hardware. - Local development and demo deployment
topology are documented. - Failure handling and test boundaries are
clear. - Open decisions that affect security, financial correctness, or
feasibility are resolved.

## 17. Mandatory instructions for AI coding tools

1.  Treat this architecture and the approved upstream documents as the
    source of truth.
2.  Do not invent Paytm integrations, credentials, APIs, or source data.
3.  Do not turn the modular monolith into microservices without an
    approved reason.
4.  Keep financial calculations in deterministic backend services.
5.  Do not give the LLM unrestricted database, SQL, shell, or network
    access.
6.  Enforce merchant isolation in backend services and database queries.
7.  Keep Ollama behind an adapter so the model runtime can be replaced.
8.  Validate all external inputs, tool calls, tool results, and model
    outputs.
9.  Preserve data provenance and distinguish recorded facts from
    estimates.
10. Do not claim actual profit or full cash visibility from incomplete
    records.
11. Do not hardcode secrets or environment-specific values.
12. Do not invent performance claims; benchmark on the target
    environment.
13. Do not add infrastructure, queues, caches, or services without a
    demonstrated need.
14. Do not silently change module boundaries or contracts. Explain
    proposed changes and update dependent documentation and tests.
15. Keep the system usable for core dashboard and expense workflows when
    the LLM is unavailable.

------------------------------------------------------------------------

**End of Document --- MI-SYSTEM-014**
