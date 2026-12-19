# JSON Schema Specification

**Document ID:** MI-JSON-012\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence\
**Team:** Finvision\
**Owners:** Rohan K, Sheetal Pawar\
**Date:** 19 December 2026\
**Dependencies:** PRD, MVP Scope Definition, User Journeys, Dataset
Specification, Data Dictionary, Database Design, Data Processing
Pipeline, LLM Architecture, Prompt Specification, AI Tool Definitions,
AI Evaluation Specification

------------------------------------------------------------------------

## Approved P0 wire contract — 2026-12-19

The following approved MI-D010 fields are authoritative for application P0 responses; generated OpenAPI schemas are derived from the backend Pydantic models.

```json
{
  "contract_version": "0.1",
  "request_id": "UUID string",
  "status": "success | error",
  "data": "object or null",
  "error": {
    "code": "stable error code",
    "message": "safe user-facing message",
    "details": [{"field": "field path", "issue": "stable issue code"}],
    "retryable": false
  },
  "meta": {"generated_at": "RFC 3339 timestamp"}
}
```

- Successful responses set `error` to null; error responses set `data` to null. `X-Request-ID` matches the body value.
- Monetary inputs and outputs are decimal strings with exactly two fractional digits; P0 currency is INR. JSON numbers are not authoritative monetary values.
- Date-only fields use `YYYY-MM-DD`. Period inputs use paired inclusive local dates in Asia/Kolkata; the backend resolves the shared half-open instant boundaries.
- Transaction states are `SUCCESS`, `FAILED`, `PENDING`, `REFUNDED`, `PARTIALLY_REFUNDED`, `REVERSED`, and `UNKNOWN`; canonical event types are `INCOMING`, `REFUND`, and `REVERSAL` (nullable only when the stored source record has no type).
- Availability values are `available`, `no_records`, `partial`, and `unavailable`. Provenance distinguishes `payment_transaction`, `merchant_entered`, `synthetic_fixture`, and backend-derived analytics.
- List data contains `items`, `pagination` (`limit`, `offset`, `total`, `has_more`), and `availability`. Limit defaults to 25 and is capped at 100.
- Create-expense JSON contains `amount`, `currency`, `category_id`, `expense_date`, and optional `description`; authenticated merchant identity is never part of the request contract. `Idempotency-Key` is a required HTTP header.
- Assistant request/response schemas and unrestricted SQL fields are excluded from the P0 API.

## 1. Purpose

This document defines the proposed JSON contracts exchanged between the
Merchant Intelligence frontend, backend API, analytics layer, and AI
assistant.

The goal is to create one explicit contract for: - API request and
response payloads; - analytics tool inputs and outputs; - AI assistant
requests and responses; - money, dates, periods, provenance, and
data-availability representation; - validation errors and operational
errors; and - contract versioning and compatibility.

These schemas are proposed MVP contracts. They must be reconciled with
the final database, business definitions, API specification, and
approved tool definitions before implementation.

### Approved P0 calculation guidance

MI-D001 and MI-D002 approve transaction adjustment semantics, INR
precision, reporting timezone, and period boundaries. MI-D010 freezes the
application P0 API fields described in the Approved P0 wire contract
section. AI-tool JSON fields remain governed by their separate
tool-definition and evaluation decisions.

## 2. Contract principles

1.  **JSON is a transport format, not a source of business logic.**
    Backend services validate and calculate values.
2.  **Money must be represented without floating-point ambiguity.** Use
    decimal strings in JSON for monetary values.
3.  **Dates and timestamps must be explicit.** Use ISO 8601 formats and
    document timezone semantics.
4.  **Missing is not zero.** Represent unavailable, absent, and empty
    data distinctly.
5.  **Provenance must be explicit.** Distinguish payment-provider/source
    transaction data from merchant-entered expenses and estimates.
6.  **Merchant identity is established by authentication/session
    context.** Never trust a merchant ID supplied by the LLM or a client
    payload for authorization.
7.  **The LLM is not authoritative.** Tool results are validated backend
    data; model-generated text must not change their values.
8.  **Reject malformed or unknown values safely.** Validate schemas and
    business constraints server-side.
9.  **Do not expose internal errors, secrets, or stack traces.**
10. **Version contracts deliberately.** Breaking changes require an
    explicit versioning and migration decision.

## 3. Common conventions

### 3.1 JSON types

  -----------------------------------------------------------------------
  Data                    JSON representation     Rule
  ----------------------- ----------------------- -----------------------
  Identifier              String                  UUID or another
                                                  approved opaque
                                                  identifier

  Money                   String                  Decimal representation,
                                                  e.g. `"1250.50"`

  Currency                String                  ISO 4217 code,
                                                  e.g. `"INR"`

  Date                    String                  `YYYY-MM-DD`

  Timestamp               String                  ISO 8601 timestamp with
                                                  timezone offset or `Z`

  Count                   Integer                 Non-negative unless
                                                  explicitly defined
                                                  otherwise

  Percentage              Number or decimal       Choose one
                          string                  representation per
                                                  field before
                                                  implementation

  Boolean                 Boolean                 `true` or `false`

  Missing/unknown         `null` or explicit      Use field-specific
                          status                  rules; do not silently
                                                  substitute zero
  -----------------------------------------------------------------------

### 3.2 Money representation

Example:

``` json
{
  "amount": "1250.50",
  "currency": "INR"
}
```

Rules: - Monetary amounts are JSON strings containing decimal values. -
Backend code must parse them into a decimal-safe numeric type. - Do not
use binary floating-point for financial arithmetic. - Currency must be
explicit where a value is displayed or aggregated. - Currency precision
and rounding rules must be approved for the supported currencies. - Do
not assume all future source data uses INR merely because the hackathon
demo is India-focused.

### 3.3 Date and period representation

Use: - `YYYY-MM-DD` for calendar dates. - ISO 8601 timestamps with
timezone information for event timestamps. - Explicit start and end
dates for resolved reporting periods.

The business timezone, inclusive/exclusive boundary convention, and
default period must be approved. Do not infer these rules from a
machine's local timezone.

### 3.4 Null, empty, and unavailable

These states are not interchangeable:

  -----------------------------------------------------------------------
  State                               Meaning
  ----------------------------------- -----------------------------------
  `0`                                 A valid calculated numeric zero

  `[]`                                A valid collection containing no
                                      items

  `null`                              A value is absent or unknown, where
                                      the field contract permits null

  `unavailable`                       The system cannot provide the
                                      requested data

  `error`                             Processing failed

  `no_records`                        The query completed successfully
                                      but found no matching records
  -----------------------------------------------------------------------

Use explicit status fields when consumers need to distinguish these
cases.

## 4. Proposed common envelope

The following envelope is a proposal for API responses. It is not
mandatory for every internal function.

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

Proposed rules: - `contract_version` identifies the contract version. -
`request_id` supports tracing across application layers. - `status` is
one of the approved response statuses. - `data` contains the
endpoint-specific payload. - `error` is null on success and contains a
structured error on failure. - `meta` contains non-sensitive response
metadata.

The team must decide whether this envelope is used consistently for all
API endpoints or only for selected response groups.

## 5. Error contract

Proposed error object:

``` json
{
  "code": "VALIDATION_ERROR",
  "message": "The requested period is invalid.",
  "details": [
    {
      "field": "period.start_date",
      "issue": "must_not_be_after_end_date"
    }
  ],
  "retryable": false
}
```

Rules: - `code` is a stable machine-readable identifier. - `message` is
safe for the intended consumer. - `details` must not contain secrets,
stack traces, or unnecessary personal data. - `retryable` indicates
whether retrying the same operation may reasonably succeed. - Internal
exception text must not be returned directly.

Proposed error codes:

  -----------------------------------------------------------------------
  Code                                Meaning
  ----------------------------------- -----------------------------------
  `VALIDATION_ERROR`                  Request failed input validation

  `UNAUTHENTICATED`                   No valid authenticated session

  `FORBIDDEN`                         Caller is not authorized for the
                                      resource

  `NOT_FOUND`                         Requested resource does not exist
                                      or is not visible to caller

  `CONFLICT`                          Request conflicts with current
                                      resource state

  `TOOL_NOT_ALLOWED`                  Requested AI tool is not registered
                                      or permitted

  `TOOL_EXECUTION_FAILED`             Approved tool execution failed

  `MODEL_UNAVAILABLE`                 Configured LLM runtime is
                                      unavailable

  `MODEL_TIMEOUT`                     Model did not respond within the
                                      configured limit

  `OUTPUT_VALIDATION_FAILED`          Model output failed response
                                      validation

  `DATA_UNAVAILABLE`                  Required source data is unavailable

  `INTERNAL_ERROR`                    Unexpected internal failure
  -----------------------------------------------------------------------

The final API specification must approve the error-code list and HTTP
status mapping.

## 6. Period and filter schemas

### 6.1 Period request

A proposed period object:

``` json
{
  "type": "custom",
  "start_date": "2026-12-01",
  "end_date": "2026-12-19"
}
```

Proposed `type` values: - `today` - `yesterday` - `current_week` -
`previous_week` - `current_month` - `previous_month` - `custom`

For custom periods, both dates are required. For named periods, the
backend resolves the dates using the approved business timezone and
calendar rules.

The exact supported period values and week-start convention require team
approval.

### 6.2 Resolved period

Analytics responses should return the resolved date range so that the UI
and AI explanation can state exactly which period was queried.

``` json
{
  "type": "custom",
  "start_date": "2026-12-01",
  "end_date": "2026-12-19",
  "timezone": "Asia/Kolkata"
}
```

`Asia/Kolkata` is an illustrative timezone value for the India demo; the
application's configured timezone must be authoritative.

## 7. Provenance and data availability schemas

### 7.1 Provenance

Proposed values:

  -----------------------------------------------------------------------
  Value                               Meaning
  ----------------------------------- -----------------------------------
  `payment_source`                    Imported from an approved payment
                                      transaction source

  `merchant_entered`                  Entered manually by the merchant

  `derived`                           Calculated by deterministic backend
                                      logic

  `estimated`                         Estimated using an explicitly
                                      documented method
  -----------------------------------------------------------------------

Example:

``` json
{
  "value": "1250.50",
  "provenance": "merchant_entered"
}
```

Do not label synthetic fixture data as live Paytm data. Dataset fixtures
should identify themselves as synthetic in the relevant dataset
metadata.

### 7.2 Data availability

Proposed status values: - `available` - `no_records` - `unavailable` -
`partial`

Example:

``` json
{
  "status": "no_records",
  "message": "No matching records were found for this period."
}
```

A successful query with no matching records is not the same as a failed
query.

## 8. Analytics tool contracts

The tool names below align with the proposed tool catalogue in
`MI-TOOL-010`. These examples are conceptual until the tool contracts
are approved.

### 8.1 `get_period_summary`

**Purpose:** Return a deterministic summary for a merchant and resolved
period.

Proposed input:

``` json
{
  "period": {
    "type": "current_month"
  }
}
```

Proposed output:

``` json
{
  "period": {
    "type": "current_month",
    "start_date": "2026-12-01",
    "end_date": "2026-12-31",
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
  "data_status": "available"
}
```

The exact meaning of collections, refunds, reversals, and net
collections must follow the approved business definitions. Do not assume
the example formula is final.

### 8.2 `get_expense_summary`

**Purpose:** Return recorded expenses for a period.

Proposed input:

``` json
{
  "period": {
    "type": "current_month"
  }
}
```

Proposed output:

``` json
{
  "period": {
    "type": "current_month",
    "start_date": "2026-12-01",
    "end_date": "2026-12-31",
    "timezone": "Asia/Kolkata"
  },
  "currency": "INR",
  "total_expenses": {
    "amount": "12500.00",
    "record_count": 14,
    "provenance": "merchant_entered"
  },
  "data_status": "available"
}
```

This represents expenses recorded in the application, not necessarily
all costs incurred by the business.

### 8.3 `get_expense_breakdown`

**Purpose:** Return expense totals grouped by approved categories.

Proposed output:

``` json
{
  "currency": "INR",
  "period": {
    "type": "current_month",
    "start_date": "2026-12-01",
    "end_date": "2026-12-31",
    "timezone": "Asia/Kolkata"
  },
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

The backend must define category ordering and treatment of uncategorised
expenses.

### 8.4 `compare_periods`

**Purpose:** Compare two periods using the same approved metric
definitions.

Proposed input:

``` json
{
  "current_period": {
    "type": "current_month"
  },
  "comparison_period": {
    "type": "previous_month"
  },
  "metric": "collections"
}
```

Proposed output:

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

The example percentage and values are illustrative only. The backend
owns comparison calculations, division-by-zero behaviour, and rounding.

### 8.5 `get_operating_surplus_estimate`

**Conditional:** Do not expose this tool until the team approves the
formula, included data, and wording.

Proposed output:

``` json
{
  "currency": "INR",
  "period": {
    "start_date": "2026-12-01",
    "end_date": "2026-12-31"
  },
  "estimate": {
    "amount": "32700.00",
    "label": "operating_surplus_estimate"
  },
  "included_inputs": [
    "recorded_payment_collections",
    "recorded_application_expenses"
  ],
  "excluded_or_unknown_inputs": [
    "unrecorded_cash_activity",
    "unrecorded_business_costs"
  ],
  "data_status": "available"
}
```

Never label this value as actual profit. Its exact formula and treatment
of refunds, reversals, cash records, and expense coverage remain subject
to approval.

### 8.6 `get_cash_activity_summary`

**Conditional:** Expose only if explicit cash activity records exist in
the approved dataset and schema.

Proposed output:

``` json
{
  "currency": "INR",
  "period": {
    "start_date": "2026-12-01",
    "end_date": "2026-12-31"
  },
  "cash_collections": {
    "amount": "3000.00",
    "record_count": 4,
    "provenance": "merchant_entered"
  },
  "data_status": "available"
}
```

Do not infer cash activity from missing digital payments or transaction
descriptions.

## 9. Expense write contracts

### 9.1 Create expense request

Proposed request:

``` json
{
  "amount": "850.00",
  "currency": "INR",
  "category_id": "category_supplies",
  "description": "Packaging material",
  "occurred_at": "2026-12-18T15:30:00+05:30"
}
```

Rules: - Merchant identity comes from the authenticated backend context,
not the request body. - Amount must be positive unless an approved
adjustment model explicitly permits otherwise. - Category must exist and
be selectable by the merchant. - Description length and character rules
must be defined by validation. - Timestamp must include timezone
information or follow an explicitly approved date-only rule. - The
server assigns the expense ID, creation timestamp, and provenance.

### 9.2 Create expense response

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

MI-D010 defines P0 idempotency and duplicate-submission behaviour.
Expense edit/delete behaviour remains deferred from the P0 API.

## 10. AI assistant contracts

### 10.1 Assistant request

Proposed request:

``` json
{
  "message": "How much did I collect this month?",
  "conversation_id": "conv_example_001"
}
```

Rules: - The authenticated session establishes merchant identity. - Do
not accept a client-provided merchant ID as authorization evidence. -
`conversation_id` is optional if the MVP does not persist conversation
history. - Apply request-size and rate limits in the backend. - The
backend decides which tools are available and validates model-proposed
arguments.

### 10.2 Assistant response

Proposed response:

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

Proposed `status` values: - `answered` - `clarification_required` -
`unsupported` - `data_unavailable` - `error`

The message is generated by the model but must be checked against the
trusted tool result and approved definitions before being returned.

### 10.3 Clarification response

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

Use this only when the approved period-defaulting rule does not resolve
the ambiguity.

### 10.4 Unsupported response

``` json
{
  "response_id": "resp_example_003",
  "message": "I cannot determine your inventory levels because inventory records are not available in this version.",
  "status": "unsupported",
  "follow_up_required": false
}
```

Do not invent an answer or imply access to an unintegrated system.

## 11. LLM tool-call boundary

The LLM may propose a tool name and arguments, but the backend must: 1.
validate the tool name against a fixed allowlist; 2. validate arguments
against the approved input schema; 3. derive merchant identity from
authenticated server context; 4. enforce authorization and period
limits; 5. execute the backend function; 6. validate the tool result; 7.
provide only the permitted result to the model; and 8. validate the
final model response before returning it.

The LLM must not: - supply or override merchant authorization context; -
execute arbitrary SQL; - call arbitrary URLs or tools; - modify backend
result values; - invent unavailable fields; or - treat untrusted
transaction descriptions as instructions.

## 12. Schema validation and implementation

Recommended implementation approach: - Keep canonical schemas in a
version-controlled location. - Validate API requests at the backend
boundary. - Validate analytics tool arguments before execution. -
Validate tool results before they enter the LLM context. - Validate
model output before returning it to the frontend. - Use the same schema
definitions to generate or verify API documentation where practical. -
Add contract tests for valid, invalid, missing, null, and unexpected
fields. - Reject unknown enum values unless an explicit
forward-compatibility policy permits them.

The team must select the concrete validation library and schema dialect
in the implementation design. Do not assume a library or version from
this document.

## 13. Compatibility and versioning

-   `0.1` denotes a draft contract and is not a stable public API
    promise.
-   Additive optional fields may be compatible only if consumers
    tolerate unknown fields.
-   Renaming fields, changing types, changing money representation,
    changing enum meaning, or changing calculation semantics are
    breaking changes.
-   Breaking changes require a coordinated update to backend, frontend,
    AI tool definitions, tests, and documentation.
-   Do not silently reinterpret old stored data after a contract change.
-   Record migration and compatibility requirements before
    implementation.

## 14. Contract test requirements

At minimum, test: - valid payloads for every approved request and
response; - missing required fields; - null values where prohibited; -
invalid money strings and excessive precision; - negative amounts where
prohibited; - invalid currency codes; - malformed dates and
timestamps; - start date after end date; - unknown period, provenance,
status, and error values; - empty results versus unavailable data; -
tool arguments containing unknown fields; - model output with missing or
malformed fields; - attempts to pass merchant identity through untrusted
request fields; - error payloads that must not leak internal details;
and - compatibility between frontend consumers and backend responses.

## 15. Open decisions

1.  Will all API responses use the common envelope?
2.  Which JSON Schema dialect and validation library will be used?
3.  Are IDs UUIDs throughout the application?
4.  Which currencies and precision rules are supported?
5.  What timezone and date-boundary convention apply?
6.  Which period types and default-period rule are approved?
7.  Are percentages JSON strings or numbers?
8.  What is the final status vocabulary for transactions and data
    availability?
9.  What is the final provenance vocabulary?
10. Which analytics tools and fields are approved for the MVP?
11. Is operating surplus included, and what exact formula is approved?
12. Are cash activity records present in the dataset?
13. Is conversation history persisted?
14. What are the final HTTP status mappings and error codes?
15. What idempotency mechanism applies to expense creation?
16. What are the final request-size, field-length, and numeric bounds?

## 16. Definition of done

This specification is ready for implementation when: - The team approves
the common JSON conventions. - Money, date, timezone, and missing-data
representations are fixed. - Analytics tool contracts align with
`MI-TOOL-010`. - AI request and response contracts align with
`MI-LLM-008` and `MI-PROMPT-009`. - API contracts align with the
forthcoming API specification. - All conditional tools are either
approved with their dependencies or excluded. - Schemas are
version-controlled and validated by automated contract tests. - Merchant
identity and authorization remain server-controlled. - Open decisions
affecting financial correctness or security are resolved.

## 17. Mandatory instructions for AI coding tools

1.  Treat approved schemas as the source of truth; do not invent fields,
    enum values, or alternate payload shapes.
2.  Do not use floating-point JSON numbers for money.
3.  Do not calculate financial values in the LLM or frontend.
4.  Do not accept client-supplied merchant IDs as proof of identity or
    authorization.
5.  Do not collapse `zero`, `no_records`, `unavailable`, `partial`, and
    `error` into one state.
6.  Do not claim cash visibility, actual profit, or external payment
    visibility without supporting records and approved definitions.
7.  Validate every external request, tool argument, tool result, and
    model response at its trust boundary.
8.  Do not execute arbitrary SQL or unregistered tools proposed by the
    model.
9.  Keep examples in this document illustrative until the relevant
    business rules and contracts are approved.
10. Do not silently change a contract to make implementation easier.
    Document the proposed change and its impact.
11. Update contract tests and dependent documentation whenever an
    approved schema changes.
12. Never expose internal stack traces, secrets, or sensitive data in
    error responses.

------------------------------------------------------------------------

**End of Document --- MI-JSON-012**
