# API Specification

**Document ID:** MI-API-013\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence\
**Team:** Finvision\
**Owners:** Rohan K, Sheetal Pawar\
**Date:** 19 December 2026\
**Dependencies:** PRD, MVP Scope Definition, User Journeys, Dataset
Specification, Data Dictionary, Database Design, Data Processing
Pipeline, LLM Architecture, Prompt Specification, AI Tool Definitions,
AI Evaluation Specification, JSON Schema Specification

------------------------------------------------------------------------

## Approved P0 implementation contract — 2026-12-19

This section records the approved MI-D010 choices and governs the P0 routes implemented in code. Where the draft below differs, this approved contract controls; future contract changes require explicit review.

- Common JSON envelope: `contract_version` (`0.1`), `request_id`, `status` (`success` or `error`), nullable `data`/`error`, and `meta.generated_at`. Errors contain `code`, `message`, `details` (`field` and `issue`), and `retryable`. `X-Request-ID` matches the body request ID.
- Authentication: public `POST /api/v1/demo/session` uses a requested persisted merchant only as demo selection. The backend resolves that merchant and issues a 30-minute HMAC-signed HttpOnly, SameSite=Lax cookie. No client-supplied merchant identifier authorizes later requests. `MI_SESSION_SIGNING_SECRET` must be configured (32 bytes minimum); `MI_ALLOWED_ORIGINS` configures browser origins; hosted deployments require Secure cookies. Writes require `X-CSRF-Token`.
- Error statuses: 422 validation, 401 unauthenticated, 404 missing/cross-merchant, 409 idempotency conflict, 503 database dependency unavailable, and 500 unexpected failure. Internal exception details are not returned.
- List pagination: `limit=25`, `offset=0`, `limit<=100`; return `total` and `has_more`. Sort fields/directions are allowlisted and order ties by record UUID.
- Money is represented as decimal strings in INR. Period dates are inclusive Asia/Kolkata local calendar dates converted by the shared backend resolver to a half-open UTC instant range. Expense dates are `YYYY-MM-DD` local dates. Responses preserve row provenance and expose data availability.
- P0 route set: health, demo session, me, dashboard summary, transactions list/detail, expenses list/create/categories, expense breakdown and compare. Transaction detail exposes persisted fields only. Expense creation is manual merchant-entered data with category UUID, positive two-decimal amount, optional description, expense date, and required merchant-scoped `Idempotency-Key` (1–100 characters). Identical replay returns the created resource; changed payload under the same key returns 409.
- Initial assistant route `POST /api/v1/assistant/ask` is implemented as a bounded first Q&A path. It requires the authenticated demo session, accepts only a question (maximum 2,000 characters), and returns a validated structured answer. Current backend orchestration handles recorded collection and expense summary questions; full allowlisted analytics tool dispatch and conversation persistence remain unimplemented. P0 must not claim actual profit, operating surplus, or cash available.

## 1. Purpose

This document defines the proposed backend HTTP API for the Merchant
Intelligence MVP.

It specifies: - endpoint responsibilities and HTTP methods; - request
and response payloads; - authentication and merchant-scoping rules; -
validation and error behaviour; - analytics and AI assistant
integration; - pagination and filtering conventions; and - API testing
and implementation requirements.

This is a proposed MVP contract, not a statement that Paytm production
APIs are available. The API is an application-owned backend interface
for the hackathon prototype.

## 2. API design principles

1.  **Backend owns business logic.** Financial calculations, period
    resolution, categorisation rules, and authorization are performed
    server-side.
2.  **Merchant isolation is mandatory.** The authenticated session
    determines the merchant context.
3.  **The client cannot select another merchant by changing an ID.**
4.  **Money uses decimal strings in JSON.** Do not use floating-point
    arithmetic for financial values.
5.  **The API uses explicit date and timezone semantics.** The
    configured business timezone is authoritative.
6.  **Validate at every boundary.** Validate query parameters, request
    bodies, database writes, tool arguments, and model output.
7.  **Errors are structured and safe.** Never expose stack traces,
    secrets, SQL, or internal exception messages.
8.  **Keep the MVP modular.** Use a modular monolith and avoid premature
    microservices.
9.  **AI is bounded by approved tools.** No unrestricted SQL or
    arbitrary tool execution.
10. **Contract changes are deliberate.** Keep API schemas and tests
    synchronized with `MI-JSON-012`.

## 3. Proposed API conventions

### 3.1 Base path

Proposed base path:

``` text
/api/v1
```

The final path prefix can be changed before implementation, but it must
be consistent across frontend, backend, tests, and API documentation.

### 3.2 Content type

Requests and responses use:

``` text
Content-Type: application/json
Accept: application/json
```

### 3.3 Authentication

The prototype authentication method is not yet selected. The API must be
implemented behind an authentication dependency or middleware boundary
so the final mechanism can be selected without changing business
services.

For every protected request: - authenticate the caller; - derive
`merchant_id` from trusted server-side session/token context; -
authorize the requested operation for that merchant; - pass the trusted
merchant context into the service layer.

Do not accept a request-body or query-string `merchant_id` as
authorization evidence. If a route contains a resource ID, the backend
must ensure that the resource belongs to the authenticated merchant.

### 3.4 Common response envelope

The following is the proposed response convention from `MI-JSON-012`:

``` json
{
  "contract_version": "0.1",
  "request_id": "req_example_001",
  "status": "success",
  "data": {},
  "error": null,
  "meta": {
    "generated_at": "2026-12-19T10:00:00+05:30"
  }
}
```

The team must decide whether every endpoint uses this envelope or
whether selected endpoints return direct resource objects. Do not mix
conventions within the same API version without documenting the reason.

### 3.5 Error response

``` json
{
  "contract_version": "0.1",
  "request_id": "req_example_002",
  "status": "error",
  "data": null,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The requested period is invalid.",
    "details": [
      {
        "field": "start_date",
        "issue": "must_not_be_after_end_date"
      }
    ],
    "retryable": false
  },
  "meta": {
    "generated_at": "2026-12-19T10:00:00+05:30"
  }
}
```

The exact envelope and error-code mapping must be frozen before frontend
integration.

### 3.6 Money and dates

-   Money values are decimal strings, for example `"1250.50"`.
-   Currency is explicit, for example `"INR"`.
-   Dates use `YYYY-MM-DD`.
-   Timestamps use ISO 8601 with timezone information.
-   The backend resolves named periods using the configured business
    timezone.
-   The timezone and date-boundary rules remain team decisions.

## 4. Endpoint inventory

The following endpoints are proposed for the MVP.

  -----------------------------------------------------------------------------------------------------------
  Method            Endpoint                                              Purpose           Priority
  ----------------- ----------------------------------------------------- ----------------- -----------------
  `GET`             `/api/v1/me`                                          Return            P0 if UI needs it
                                                                          authenticated     
                                                                          demo-user context 

  `GET`             `/api/v1/dashboard/summary`                           Dashboard         P0
                                                                          financial summary 

  `GET`             `/api/v1/transactions`                                List transactions P0

  `GET`             `/api/v1/transactions/{transaction_id}`               Transaction       P0 if detail view
                                                                          detail            exists

  `GET`             `/api/v1/expenses`                                    List recorded     P0
                                                                          expenses          

  `POST`            `/api/v1/expenses`                                    Create a manual   P0
                                                                          expense           

  `GET`             `/api/v1/expenses/categories`                         List selectable   P0
                                                                          categories        

  `GET`             `/api/v1/analytics/expense-breakdown`                 Expense totals by P0
                                                                          category          

  `GET`             `/api/v1/analytics/compare`                           Compare two       P0
                                                                          periods           

  `POST`            `/api/v1/assistant/messages`                          Submit a question P0
                                                                          to the AI         
                                                                          assistant         

  `GET`             `/api/v1/assistant/conversations/{conversation_id}`   Retrieve          Conditional
                                                                          conversation      
                                                                          history           

  `GET`             `/api/v1/health`                                      Basic application P0 for local
                                                                          health check      operation
  -----------------------------------------------------------------------------------------------------------

A route should not be implemented merely because it appears in this
proposal. Confirm it against the final MVP screens and user journeys.

## 5. Endpoint specifications

### 5.1 `GET /api/v1/me`

**Purpose:** Return the authenticated demo-user context needed by the
frontend.

Authentication: required unless the team explicitly chooses a public
demo session model.

Example response data:

``` json
{
  "user_id": "user_example_001",
  "merchant": {
    "merchant_id": "merchant_example_001",
    "display_name": "Rajesh Grocery Store"
  }
}
```

Rules: - The merchant context is derived from the authenticated
session. - Do not return credentials, secrets, or internal authorization
metadata. - Display names are presentation data, not identity proof.

### 5.2 `GET /api/v1/dashboard/summary`

**Purpose:** Provide the dashboard's summary metrics for a selected
period.

Example query:

``` text
GET /api/v1/dashboard/summary?period=current_month
```

Custom period example:

``` text
GET /api/v1/dashboard/summary?start_date=2026-12-01&end_date=2026-12-19
```

Example response data:

``` json
{
  "period": {
    "type": "custom",
    "start_date": "2026-12-01",
    "end_date": "2026-12-19",
    "timezone": "Asia/Kolkata"
  },
  "currency": "INR",
  "collections": {
    "amount": "45200.00",
    "transaction_count": 86,
    "provenance": "payment_source"
  },
  "refunds": {
    "amount": "1200.00",
    "transaction_count": 2,
    "provenance": "payment_source"
  },
  "recorded_expenses": {
    "amount": "12500.00",
    "record_count": 14,
    "provenance": "merchant_entered"
  },
  "data_status": "available"
}
```

Rules: - All figures are calculated by backend analytics services. -
Collections and refunds must follow approved transaction-status and sign
conventions. - Do not label the difference between collections and
recorded expenses as actual profit. - The response must clearly
distinguish payment-source data from merchant-entered expenses. - The
values above are illustrative, not expected production or fixture
values.

### 5.3 `GET /api/v1/transactions`

**Purpose:** Return a paginated list of transactions belonging to the
authenticated merchant.

Proposed query parameters:

  -----------------------------------------------------------------------
  Parameter         Type              Required          Meaning
  ----------------- ----------------- ----------------- -----------------
  `start_date`      Date              No                Inclusive start
                                                        date, subject to
                                                        approved boundary
                                                        convention

  `end_date`        Date              No                End date, subject
                                                        to approved
                                                        boundary
                                                        convention

  `status`          String            No                Approved
                                                        canonical
                                                        transaction
                                                        status

  `page`            Integer           No                Page number;
                                                        default to be
                                                        agreed

  `page_size`       Integer           No                Page size;
                                                        enforce a
                                                        server-side
                                                        maximum

  `sort`            String            No                Approved sort
                                                        field and
                                                        direction
  -----------------------------------------------------------------------

Example:

``` text
GET /api/v1/transactions?start_date=2026-12-01&end_date=2026-12-19&page=1&page_size=20
```

Example response data:

``` json
{
  "items": [
    {
      "transaction_id": "txn_example_001",
      "occurred_at": "2026-12-18T15:30:00+05:30",
      "amount": "850.00",
      "currency": "INR",
      "status": "SUCCESS",
      "description": "Customer payment",
      "provenance": "payment_source"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 86,
    "total_pages": 5
  },
  "data_status": "available"
}
```

Rules: - Merchant scoping is mandatory in the database query. - Validate
page and page size; do not permit unbounded result retrieval. -
Allowlist sort fields and directions. - Do not expose unnecessary payer
identifiers or sensitive payment details. - The final status enum must
match the approved dataset and data dictionary.

### 5.4 `GET /api/v1/transactions/{transaction_id}`

**Purpose:** Return one transaction if it belongs to the authenticated
merchant.

Example response data:

``` json
{
  "transaction_id": "txn_example_001",
  "occurred_at": "2026-12-18T15:30:00+05:30",
  "amount": "850.00",
  "currency": "INR",
  "status": "SUCCESS",
  "description": "Customer payment",
  "provenance": "payment_source"
}
```

Rules: - Query by both transaction ID and authenticated merchant ID. -
Do not reveal whether a transaction ID belongs to another merchant. -
Return the agreed not-found response for nonexistent or non-visible
records.

### 5.5 `GET /api/v1/expenses`

**Purpose:** List expenses manually recorded in the application.

Proposed query parameters: - `start_date` - `end_date` - `category_id` -
`page` - `page_size` - approved sort fields

Example response data:

``` json
{
  "items": [
    {
      "expense_id": "exp_example_001",
      "amount": "850.00",
      "currency": "INR",
      "category_id": "category_supplies",
      "category_name": "Supplies",
      "description": "Packaging material",
      "occurred_at": "2026-12-18T15:30:00+05:30",
      "provenance": "merchant_entered"
    }
  ],
  "pagination": {
    "page": 1,
    "page_size": 20,
    "total_items": 14,
    "total_pages": 1
  },
  "data_status": "available"
}
```

Rules: - These are application-recorded expenses, not guaranteed to be
every business cost. - Merchant scoping is mandatory. - Empty results
must be represented consistently with the approved data-availability
contract.

### 5.6 `POST /api/v1/expenses`

**Purpose:** Record a manual expense.

Example request:

``` json
{
  "amount": "850.00",
  "currency": "INR",
  "category_id": "category_supplies",
  "description": "Packaging material",
  "occurred_at": "2026-12-18T15:30:00+05:30"
}
```

Example response data:

``` json
{
  "expense_id": "exp_example_001",
  "amount": "850.00",
  "currency": "INR",
  "category_id": "category_supplies",
  "description": "Packaging material",
  "occurred_at": "2026-12-18T15:30:00+05:30",
  "provenance": "merchant_entered",
  "created_at": "2026-12-19T10:05:00+05:30"
}
```

Validation: - Amount must follow the approved positive-amount and
precision rules. - Currency must be supported. - Category must exist and
be available to the merchant. - Description must meet approved length
and content rules. - Timestamp must follow the approved timezone
rules. - Merchant ID, expense ID, provenance, and creation timestamp are
server-controlled.

The team must decide whether to support an idempotency key to prevent
duplicate submissions after retries.

### 5.7 `GET /api/v1/expenses/categories`

**Purpose:** Return categories selectable when recording expenses.

Example response data:

``` json
{
  "items": [
    {
      "category_id": "category_rent",
      "name": "Rent",
      "is_active": true
    },
    {
      "category_id": "category_supplies",
      "name": "Supplies",
      "is_active": true
    }
  ]
}
```

Rules: - Return only categories available for selection. - Category IDs
and names must come from the approved category dataset or database. - Do
not generate categories dynamically from LLM output.

### 5.8 `GET /api/v1/analytics/expense-breakdown`

**Purpose:** Return expense totals grouped by category for a selected
period.

Example query:

``` text
GET /api/v1/analytics/expense-breakdown?period=current_month
```

Example response data:

``` json
{
  "period": {
    "start_date": "2026-12-01",
    "end_date": "2026-12-31",
    "timezone": "Asia/Kolkata"
  },
  "currency": "INR",
  "categories": [
    {
      "category_id": "category_rent",
      "category_name": "Rent",
      "amount": "6000.00",
      "record_count": 1
    },
    {
      "category_id": "category_supplies",
      "category_name": "Supplies",
      "amount": "4000.00",
      "record_count": 8
    }
  ],
  "data_status": "available"
}
```

Rules: - Use the same period resolution and expense inclusion rules as
other analytics endpoints. - Define treatment of uncategorised
expenses. - Sort categories deterministically, with the ordering rule
documented. - Return a valid no-records state when there are no matching
expenses.

### 5.9 `GET /api/v1/analytics/compare`

**Purpose:** Compare an approved metric across two periods.

Example query:

``` text
GET /api/v1/analytics/compare?metric=collections&current_period=current_month&comparison_period=previous_month
```

Example response data:

``` json
{
  "metric": "collections",
  "currency": "INR",
  "current": {
    "amount": "45200.00",
    "period": {
      "start_date": "2026-12-01",
      "end_date": "2026-12-31"
    }
  },
  "comparison": {
    "amount": "39800.00",
    "period": {
      "start_date": "2026-11-01",
      "end_date": "2026-11-30"
    }
  },
  "change": {
    "amount": "5400.00",
    "percentage": "13.57",
    "direction": "increase"
  },
  "data_status": "available"
}
```

Rules: - `metric` must be an allowlisted metric. - Both periods must be
resolved by backend logic. - Backend owns change and percentage
calculations. - Define behaviour when the comparison amount is zero or
unavailable. - Do not compare incompatible currencies or different
metric definitions.

### 5.10 `POST /api/v1/assistant/messages`

**Purpose:** Submit a merchant question to the bounded AI assistant.

Example request:

``` json
{
  "message": "How much did I collect this month?",
  "conversation_id": "conv_example_001"
}
```

Example answered response data:

``` json
{
  "conversation_id": "conv_example_001",
  "response_id": "resp_example_001",
  "message": "Your recorded collections for the selected month are ₹45,200.00.",
  "status": "answered",
  "data_references": [
    {
      "type": "period_summary",
      "period": {
        "start_date": "2026-12-01",
        "end_date": "2026-12-31"
      },
      "provenance": "payment_source"
    }
  ],
  "follow_up_required": false
}
```

Example clarification response data:

``` json
{
  "response_id": "resp_example_002",
  "message": "Which period would you like to review?",
  "status": "clarification_required",
  "follow_up_required": true,
  "clarification": {
    "field": "period",
    "reason": "required_to_answer"
  }
}
```

Rules: - Merchant context is derived from authenticated server
context. - Enforce message-length, rate, and timeout limits. - The model
may select only registered tools. - Backend validates tool name and
arguments before execution. - Backend tool results are the financial
source of truth. - Validate final model output against the approved
response contract. - If the model runtime or tool fails, return a safe
error or unavailable response; do not invent a result. - Do not expose
system prompts, internal tool configuration, secrets, or another
merchant's data. - Conversation persistence is conditional on the MVP
decision.

### 5.11 `GET /api/v1/assistant/conversations/{conversation_id}`

**Conditional:** Implement only if conversation history is persisted and
required by the UI.

Rules: - Verify conversation ownership against authenticated merchant
context. - Return only messages the current merchant is authorized to
access. - Define retention and deletion behaviour before enabling
persistence. - Do not treat a conversation ID as authorization.

### 5.12 `GET /api/v1/health`

**Purpose:** Provide a minimal health status for local development and
demo operations.

Example response data:

``` json
{
  "status": "healthy",
  "service": "merchant-intelligence-api"
}
```

Do not return environment variables, database credentials, model
secrets, internal paths, or detailed infrastructure information. If
dependency health is exposed, keep it minimal and safe.

## 6. Period resolution rules

The API may accept either a named period or a custom date range, but it
must not accept contradictory or incomplete combinations.

Proposed rules: - If `period` is supplied, do not also accept
`start_date` and `end_date` unless the contract explicitly defines
precedence. - If a custom range is requested, both dates are required. -
Reject invalid dates and start dates after end dates. - Resolve named
periods using the configured business timezone. - Return resolved dates
in analytics responses. - Define maximum historical range and
future-date behaviour before implementation. - Define whether end dates
are inclusive and how timestamps at day boundaries are handled.

The default period when the user omits a period must be approved and
applied consistently across dashboard, analytics, and AI tools.

## 7. Authentication, authorization, and data isolation

### 7.1 Authentication boundary

Authentication is a replaceable application dependency until the team
selects a demo mechanism. Protected routes must not be written with
implicit trust in frontend-supplied merchant identifiers.

### 7.2 Merchant scoping

Every merchant-owned read or write must be scoped by the authenticated
merchant ID.

Examples of required query behaviour: - list transactions for
authenticated merchant only; - fetch transaction by ID and authenticated
merchant ID; - list expenses for authenticated merchant only; - create
expense with merchant ID assigned by server; - load analytics using
authenticated merchant context; - execute AI tools with authenticated
merchant context.

### 7.3 Security tests

At minimum: - Merchant A cannot retrieve Merchant B's transaction by
guessing its ID. - Merchant A cannot retrieve Merchant B's expense by
guessing its ID. - Merchant A cannot query Merchant B's analytics by
changing request parameters. - Merchant A cannot retrieve Merchant B's
conversation. - A model-generated tool call cannot override merchant
context. - Client-supplied `merchant_id` fields are ignored or rejected
according to the final request schema. - Unauthorized requests fail
safely without revealing resource existence.

Prompt instructions are not an authorization mechanism. Enforce
isolation in backend code and database queries.

## 8. Pagination, sorting, and filtering

For list endpoints: - Use one consistent pagination convention. -
Enforce a maximum page size. - Validate page values and reject invalid
negative values. - Allowlist sort fields. - Use deterministic secondary
ordering to avoid duplicate or missing rows between pages where
feasible. - Validate date range and category/status filters. - Return
pagination metadata consistently.

The team must choose offset pagination or cursor pagination. Offset
pagination is likely sufficient for a small synthetic MVP dataset, but
this is a proposal rather than a fixed requirement.

## 9. Validation and error mapping

Proposed HTTP mapping:

  -----------------------------------------------------------------------
  HTTP status                         Use
  ----------------------------------- -----------------------------------
  `200`                               Successful read or operation

  `201`                               Resource created

  `400`                               Malformed request or invalid query
                                      combination

  `401`                               Unauthenticated

  `403`                               Authenticated but not authorized

  `404`                               Resource not found or not visible

  `409`                               Conflict or duplicate operation

  `422`                               Structurally valid request with
                                      invalid field values, if selected

  `429`                               Rate limit exceeded

  `500`                               Unexpected internal error

  `503`                               Required dependency unavailable

  `504`                               Dependency timeout, if exposed at
                                      the API boundary
  -----------------------------------------------------------------------

The team must approve the final mapping and use it consistently.

Validation must cover: - request body schema; - query parameter types
and combinations; - supported currency and amount precision; - date and
timestamp validity; - category existence and availability; - pagination
bounds; - assistant message length; - tool name and argument allowlists;
and - model response schema.

## 10. AI and analytics service boundaries

The HTTP API layer should not contain financial formulas or direct
prompt construction logic.

Proposed flow:

``` text
Frontend
   |
   v
API route
   |
   +----> Authentication / merchant context
   |
   v
Application service
   |
   +----> Analytics service ----> Database
   |
   +----> Expense service ------> Database
   |
   +----> Assistant orchestrator
                 |
                 v
           Approved tool registry
                 |
                 v
           Analytics services
                 |
                 v
             Ollama runtime
                 |
                 v
         Output validation
   |
   v
JSON response
```

Rules: - API routes validate and delegate to services. - Analytics
services own deterministic calculations. - Assistant orchestration
coordinates approved tools and the model. - Database access is scoped by
merchant context. - The LLM never receives unrestricted database
access. - The LLM must not be able to call arbitrary network endpoints
or execute arbitrary SQL.

## 11. Observability and operational requirements

For each request, record where appropriate: - request ID; - endpoint and
method; - authenticated merchant reference in a privacy-safe form; -
response status; - duration; - validation or dependency error code; -
assistant model/prompt/tool version identifiers for AI requests.

Do not log: - passwords, tokens, API keys, or secrets; - full payment
credentials; - unnecessary payer/customer personal data; - unrestricted
raw prompts or tool payloads where they may contain sensitive
information.

The team must define logging retention and access permissions. Use
synthetic fixtures for development and demo wherever possible.

## 12. API testing requirements

### 12.1 Unit tests

-   request validation;
-   period resolution;
-   service-level authorization context;
-   error mapping;
-   pagination and sorting validation;
-   response serialization.

### 12.2 Integration tests

-   endpoint-to-database behaviour;
-   merchant-scoped transaction and expense queries;
-   expense creation and duplicate handling;
-   analytics response values against known fixtures;
-   AI orchestration with mocked model and tools;
-   model-unavailable and tool-failure paths.

### 12.3 Security tests

-   cross-merchant IDOR attempts;
-   client-supplied merchant ID tampering;
-   unauthorized conversation access;
-   invalid tool names and arguments;
-   injection attempts through assistant messages and transaction
    descriptions;
-   rate and request-size limits.

### 12.4 Contract tests

-   all successful responses conform to `MI-JSON-012`;
-   all errors conform to the approved error schema;
-   money fields use decimal strings;
-   dates and timestamps follow approved formats;
-   enum values match the canonical data dictionary;
-   frontend types match API schemas.

## 13. Implementation conventions

Proposed backend conventions: - Keep route handlers thin. - Put business
logic in service modules. - Keep database models separate from public
API schemas. - Use explicit request and response models. - Keep
analytics queries centralized and testable. - Use database transactions
for writes. - Use migrations for schema changes. - Use dependency
injection for authentication, database sessions, and model runtime. -
Keep Ollama integration behind an adapter. - Avoid route handlers that
call the LLM directly or construct arbitrary SQL.

These are architectural conventions, not a mandate for a specific
library version. Confirm the final implementation stack in
`MI-SYSTEM-014`.

## 14. Open decisions

1.  Which authentication method will the demo use?
2.  Is `/api/v1/me` required by the final UI?
3.  Will the common response envelope be used on every endpoint?
4.  What is the business timezone and date-boundary convention?
5.  What is the default reporting period?
6.  What are the maximum query date range and page size?
7.  Will list endpoints use offset or cursor pagination?
8.  Which transaction statuses and filters are supported?
9.  Which metrics are approved for comparison?
10. Is operating surplus estimate included in the MVP?
11. Is cash activity represented in the dataset?
12. Is conversation history persisted?
13. Is expense idempotency required?
14. What is the final HTTP status and error-code mapping?
15. What request and response size limits apply?
16. What rate limits and timeout values are appropriate for the demo
    hardware?
17. Which endpoints are required by the final screen design?

## 15. Definition of done

The API specification is ready for implementation when: - Every P0
screen and user journey maps to an approved endpoint. - Request and
response schemas align with `MI-JSON-012`. - Endpoint ownership and
service boundaries are clear. - Authentication and merchant-scoping
behaviour are approved. - Period, money, pagination, and error
conventions are fixed. - Conditional endpoints are either approved or
removed from MVP scope. - API contract tests and merchant-isolation
tests are defined. - The frontend and backend teams can implement
against the same contract without guessing.

## 16. Mandatory instructions for AI coding tools

1.  Treat the approved API and JSON contracts as the source of truth.
2.  Do not invent external Paytm endpoints, credentials, integrations,
    or provider payloads.
3.  Do not accept merchant identity from an untrusted client field.
4.  Scope every merchant-owned database query and write using
    authenticated server context.
5.  Do not place financial calculations in route handlers, frontend
    code, or LLM prompts.
6.  Use decimal-safe money handling and decimal-string JSON values.
7.  Do not use unrestricted SQL generation or execution by the LLM.
8.  Validate all request, response, tool, and model-output boundaries.
9.  Do not expose secrets, stack traces, SQL, or sensitive records in
    API responses or logs.
10. Preserve distinctions between payment-source transactions,
    merchant-entered expenses, derived values, and estimates.
11. Do not label operating surplus estimates as actual profit.
12. Do not implement conditional features until their data and business
    rules are approved.
13. Do not silently alter endpoint paths, payloads, status codes, or
    enum values. Document proposed changes and update dependent
    contracts and tests.
14. Do not claim a route is complete until its validation,
    authorization, error, and test paths are implemented.

------------------------------------------------------------------------

**End of Document --- MI-API-013**
