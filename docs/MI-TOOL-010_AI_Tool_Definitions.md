# MI-TOOL-010 --- AI Tool Definitions

  -----------------------------------------------------------------------
  Document control                    Value
  ----------------------------------- -----------------------------------
  Document ID                         MI-TOOL-010

  Product                             Paytm Merchant Intelligence

  Team                                Finvision

  Version                             0.1

  Status                              Draft for team review

  Date                                19 December 2026

  Depends on                          MI-PRD-001, MI-SCOPE-002,
                                      MI-JOURNEY-003, MI-DATA-004,
                                      MI-DICT-005, MI-DB-006,
                                      MI-PIPE-007, MI-LLM-008,
                                      MI-PROMPT-009
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 1. Purpose

This document defines the bounded backend capabilities that the Merchant
Intelligence LLM assistant may request.

The tools form a controlled interface between natural-language questions
and deterministic backend analytics. They are not direct database
operations and must not expose unrestricted SQL, arbitrary code
execution or financial write operations.

The tool names and schemas in this document are proposed MVP contracts.
They must be reviewed against the final dataset, business definitions
and API specification before implementation.

## 2. Design principles

1.  **Allowlist only:** the model may request only tools explicitly
    registered by the backend.
2.  **Backend authority:** the backend resolves merchant identity and
    enforces access.
3.  **Deterministic computation:** every financial result is calculated
    by backend code or database queries.
4.  **Read-only assistant:** MVP AI tools do not create, update or
    delete financial records.
5.  **Strict schemas:** reject unknown fields, invalid types, invalid
    ranges and unsupported enum values.
6.  **Minimal data:** return only the fields needed to answer the
    question.
7.  **Traceability:** every tool call has a request correlation ID and
    auditable outcome.
8.  **No hidden assumptions:** metric definitions, date semantics and
    refund rules must be approved.
9.  **Bounded execution:** enforce limits for execution time, result
    size and calls per assistant request.
10. **No model trust:** model-provided arguments and outputs are
    untrusted until validated.

## 3. Tool execution architecture

``` text
Merchant question
       |
       v
LLM proposes an allowlisted tool and arguments
       |
       v
Backend tool-call validator
       |
       +---- invalid ------> Reject tool call
       |
       v
Backend injects authenticated merchant context
       |
       v
Tool registry / dispatcher
       |
       v
Analytics service
       |
       v
Merchant-scoped database query
       |
       v
Deterministic calculation
       |
       v
Tool result schema validation
       |
       v
LLM explanation
       |
       v
Final response validation
```

The model must never supply the authoritative merchant ID. The
dispatcher obtains it from the authenticated or controlled demo session
and passes it internally to the analytics service.

## 4. Tool catalogue

Proposed P0 tool set:

  ----------------------------------------------------------------------------------------
  Tool ID           Proposed tool name                 Purpose           Priority
  ----------------- ---------------------------------- ----------------- -----------------
  TOOL-001          `get_period_summary`               Summarise         P0
                                                       transactions and  
                                                       collections for a 
                                                       period            

  TOOL-002          `get_expense_summary`              Summarise         P0
                                                       recorded expenses 
                                                       for a period      

  TOOL-003          `get_expense_breakdown`            Group recorded    P0
                                                       expenses by       
                                                       category          

  TOOL-004          `compare_periods`                  Compare an        P0
                                                       approved metric   
                                                       across two        
                                                       periods           

  TOOL-005          `get_operating_surplus_estimate`   Calculate a       P0, subject to
                                                       bounded estimate  formula approval
                                                       using approved    
                                                       included records  

  TOOL-006          `get_cash_activity_summary`        Summarise         Conditional; only
                                                       explicitly        if source data
                                                       recorded cash     supports it
                                                       activity          
  ----------------------------------------------------------------------------------------

The final P0 set must match the approved scope and actual data coverage.
A tool must not be registered if its required data or business
definition is unavailable.

## 5. Common contract rules

### 5.1 Common request metadata

The following metadata is created by the backend, not supplied as
trusted model arguments:

  Field            Meaning
  ---------------- --------------------------------------------------
  `request_id`     Correlation identifier for the assistant request
  `merchant_id`    Merchant resolved from the server-side session
  `tool_name`      Registered tool being executed
  `tool_version`   Version of the tool contract/implementation
  `requested_at`   Backend request timestamp

These fields may be used internally for logging and execution. They are
not a mechanism for the model to choose a merchant.

### 5.2 Common response envelope

Proposed conceptual response:

``` json
{
  "status": "success",
  "tool_name": "get_period_summary",
  "tool_version": "0.1",
  "data": {},
  "metadata": {
    "period_start": "2026-12-01",
    "period_end": "2026-12-31",
    "currency": "INR",
    "data_basis": "recorded_transactions"
  },
  "limitations": []
}
```

This is illustrative, not the final JSON Schema. The canonical API and
JSON contracts belong in MI-JSON-012 and MI-API-013.

Possible status values: - `success` - `no_data` - `unavailable` -
`invalid_request` - `error`

The team must align these values with the final response contract.

### 5.3 Common validation

Every tool must: - Reject unknown arguments. - Validate types, lengths,
enum values and date ranges. - Enforce a maximum period length once
approved. - Reject invalid or reversed date ranges. - Resolve merchant
context server-side. - Use parameterised queries. - Return currency and
period metadata where relevant. - Return an explicit no-data state
rather than fabricating zero. - Avoid returning raw personal or
payment-sensitive details. - Apply a bounded execution timeout. - Log
safe metadata, not unnecessary raw records.

## 6. TOOL-001 --- `get_period_summary`

### Purpose

Retrieve a deterministic summary of transaction activity for one
merchant and a specified period.

### Proposed input schema

``` json
{
  "period_start": "YYYY-MM-DD",
  "period_end": "YYYY-MM-DD"
}
```

  ------------------------------------------------------------------------
  Field            Type                          Required Validation
  ---------------- ---------------- --------------------- ----------------
  `period_start`   string/date                        Yes Valid date under
                                                          approved date
                                                          rules

  `period_end`     string/date                        Yes Valid date; not
                                                          earlier than
                                                          start
  ------------------------------------------------------------------------

The model must not provide `merchant_id`. The backend supplies it from
the current session.

### Proposed output data

``` json
{
  "total_collections": "125000.00",
  "successful_transaction_count": 240,
  "refund_total": "2500.00",
  "net_collections": "122500.00"
}
```

The example values are illustrative only. The final fields depend on
approved transaction and refund definitions.

### Calculation ownership

The backend owns: - Status inclusion/exclusion. - Refund and reversal
treatment. - Gross versus net collection definitions. - Transaction
count definition. - Decimal precision and rounding.

Do not implement these fields until the calculation definitions are
approved.

### Expected use

-   "How much did I collect this month?"
-   "How many successful transactions did I receive last week?"

## 7. TOOL-002 --- `get_expense_summary`

### Purpose

Retrieve the total and count of merchant-entered or otherwise approved
recorded expenses for a period.

### Proposed input schema

``` json
{
  "period_start": "YYYY-MM-DD",
  "period_end": "YYYY-MM-DD"
}
```

### Proposed output data

``` json
{
  "recorded_expense_total": "18500.00",
  "expense_count": 32,
  "currency": "INR",
  "data_basis": "merchant_entered_expenses"
}
```

Example values are illustrative.

### Calculation ownership

The backend must define: - Which expense statuses are included. - Which
dates determine period inclusion. - Currency handling. - Treatment of
edited or deleted expenses. - Rounding and precision.

### Expected use

-   "How much did I record as expenses this month?"
-   "How many expenses did I add last week?"

The assistant must describe the result as recorded expenses, not all
business costs.

## 8. TOOL-003 --- `get_expense_breakdown`

### Purpose

Retrieve recorded expense totals grouped by configured expense category.

### Proposed input schema

``` json
{
  "period_start": "YYYY-MM-DD",
  "period_end": "YYYY-MM-DD"
}
```

### Proposed output data

``` json
{
  "currency": "INR",
  "data_basis": "merchant_entered_expenses",
  "categories": [
    {
      "category_id": "category-id",
      "category_name": "Rent",
      "amount": "8000.00",
      "expense_count": 1
    }
  ]
}
```

Example category and values are illustrative.

### Calculation ownership

The backend calculates: - Total per category. - Expense count per
category. - Category ordering. - Percentage share, only if approved and
calculated by the backend.

If category percentage is not returned, the LLM must not calculate it.

### Expected use

-   "Where am I spending the most?"
-   "Show my expense categories this month."

Do not infer categories from transaction descriptions unless a
separately approved categorisation capability is implemented.

## 9. TOOL-004 --- `compare_periods`

### Purpose

Compare one approved metric across two date ranges.

### Proposed input schema

``` json
{
  "metric": "recorded_expenses",
  "current_period_start": "YYYY-MM-DD",
  "current_period_end": "YYYY-MM-DD",
  "comparison_period_start": "YYYY-MM-DD",
  "comparison_period_end": "YYYY-MM-DD"
}
```

Proposed metric enum: - `collections` - `recorded_expenses` -
`successful_transaction_count`

Only metrics with approved definitions may be enabled.

### Proposed output data

``` json
{
  "metric": "recorded_expenses",
  "currency": "INR",
  "current_period": {
    "start": "2026-12-01",
    "end": "2026-12-19",
    "value": "18500.00"
  },
  "comparison_period": {
    "start": "2026-11-01",
    "end": "2026-11-19",
    "value": "16000.00"
  },
  "absolute_change": "2500.00",
  "percentage_change": "15.625",
  "direction": "increased"
}
```

All values are illustrative.

### Calculation ownership

The backend calculates: - Both period values. - Absolute change. -
Percentage change, including zero-denominator behaviour. - Direction. -
Any comparability warning.

The backend must not compare unlike period lengths without an explicit
product rule. The model must not derive the difference or percentage
itself.

### Expected use

-   "Are my expenses higher than last month?"
-   "Compare collections for these two periods."

## 10. TOOL-005 --- `get_operating_surplus_estimate`

### Purpose

Return a clearly labelled estimate based on a specifically approved
subset of recorded collections and expenses.

This tool must remain disabled until the formula, included statuses,
date rules and limitations are approved.

### Proposed input schema

``` json
{
  "period_start": "YYYY-MM-DD",
  "period_end": "YYYY-MM-DD"
}
```

### Proposed output data

``` json
{
  "metric_name": "operating_surplus_estimate",
  "amount": "106500.00",
  "currency": "INR",
  "formula_version": "pending_approval",
  "included_data": [
    "approved_collection_records",
    "recorded_expenses"
  ],
  "limitations": [
    "This is not actual profit.",
    "Unrecorded business costs may not be included."
  ]
}
```

The example formula metadata and values are illustrative placeholders,
not an approved formula.

### Mandatory restrictions

-   Do not label this metric actual profit, net profit or take-home
    income.
-   Do not imply completeness of business costs.
-   Do not include cash or external payment activity unless present in
    approved records.
-   Return the exact backend caveats.
-   Do not register this tool before business approval.

## 11. TOOL-006 --- `get_cash_activity_summary`

### Purpose

Summarise cash activity only if cash records are explicitly present in
the approved dataset and the feature is accepted into scope.

### Conditional availability

This tool must not be implemented or registered merely because merchants
may receive cash. It is available only when the source data or a
separately approved merchant-entry workflow records cash activity.

### Proposed input schema

``` json
{
  "period_start": "YYYY-MM-DD",
  "period_end": "YYYY-MM-DD"
}
```

### Proposed output data

``` json
{
  "recorded_cash_total": "12000.00",
  "record_count": 18,
  "currency": "INR",
  "data_basis": "explicitly_recorded_cash_activity"
}
```

Values are illustrative.

### Mandatory restrictions

-   Do not infer cash collections from transaction totals.
-   Do not estimate cash received from bank deposits.
-   Do not claim complete cash visibility.
-   If no approved cash records exist, do not register the tool; return
    an explicit unavailable capability state through the assistant.

## 12. Date and period interpretation

The model may identify a relative period phrase, but the backend must
resolve and validate the final dates under a documented policy.

Examples such as "today", "this week", "this month" and "last month"
require approved: - Business timezone. - Calendar definitions. -
Inclusive/exclusive boundary semantics. - Current-date source. -
Comparison-period rules.

Do not assume these rules in tool code. If the model cannot resolve the
request safely, it should ask for clarification.

## 13. Merchant identity and isolation

Merchant identity is a security context, not a model-controlled filter.

Required execution sequence:

1.  Authenticate or validate the controlled demo session.
2.  Resolve the merchant ID on the server.
3.  Validate the model's requested tool and arguments.
4.  Inject merchant ID internally.
5.  Execute a merchant-scoped analytics function.
6.  Validate the result before returning it.

The model must never be allowed to: - Supply or override the merchant
identity. - Ask a tool to search all merchants. - Modify merchant
filters through free text. - Access another merchant's data by changing
a tool argument.

Add negative tests for every tool.

## 14. Tool registry and dispatcher

The registry should define for each tool: - Stable tool name. -
Version. - Description. - Strict input schema. - Backend handler. -
Required permission. - Maximum execution time. - Maximum result size. -
Enabled/disabled status. - Associated analytics definition.

The dispatcher should: - Reject unregistered tools. - Reject disabled
tools. - Reject invalid arguments. - Resolve merchant context
server-side. - Apply execution limits. - Return a standard response
envelope. - Record a safe audit event.

The exact implementation structure is an engineering decision. Do not
create a dynamic plugin system for the MVP unless there is a
demonstrated need.

## 15. Error taxonomy

  --------------------------------------------------------------------------
  Error code                 Meaning                 Expected handling
  -------------------------- ----------------------- -----------------------
  `TOOL_UNKNOWN`             Tool name is not        Reject; no execution
                             registered              

  `TOOL_DISABLED`            Tool exists but is not  Return unavailable
                             enabled                 capability

  `TOOL_INVALID_ARGUMENTS`   Input fails schema      Reject; optionally ask
                             validation              clarification

  `TOOL_UNAUTHORISED`        Session cannot access   Deny
                             the requested merchant  
                             context                 

  `TOOL_NO_DATA`             Valid query returned no Preserve no-data state
                             matching records        

  `TOOL_DATA_UNAVAILABLE`    Required source or      Explain limitation
                             metric is unavailable   

  `TOOL_TIMEOUT`             Execution exceeded      Return controlled
                             configured time         timeout

  `TOOL_DATABASE_ERROR`      Analytics query failed  Return controlled
                                                     error; do not guess

  `TOOL_RESULT_INVALID`      Backend result failed   Do not pass result to
                             its output contract     model

  `TOOL_INTERNAL_ERROR`      Unexpected internal     Return generic error
                             failure                 and log correlation ID
  --------------------------------------------------------------------------

These are proposed error identifiers and must align with MI-JSON-012 and
MI-API-013 before implementation.

## 16. Performance and resource limits

Set explicit limits for: - Tool calls per assistant request. - Maximum
date-range length. - Query execution time. - Result row count. - Result
payload size. - Concurrent requests. - Retry count.

The values must be selected after measuring the dataset, database and
Ollama environment. Do not invent numeric limits in implementation.

Avoid returning entire transaction histories to the LLM. Prefer
aggregate results and minimal supporting context.

## 17. Testing requirements

### Contract tests

-   Every tool accepts valid arguments.
-   Every tool rejects unknown arguments.
-   Invalid dates and reversed ranges are rejected.
-   Unsupported metric values are rejected.
-   Output matches the defined schema.
-   No tool returns data for an unauthorised merchant.

### Calculation tests

-   Period summary follows approved transaction status rules.
-   Expense summary includes only approved expense records.
-   Category totals reconcile with the included expense total.
-   Period comparison handles equal values and zero denominators.
-   Operating surplus estimate follows the approved formula and labels.
-   Cash summary is unavailable when no approved cash data exists.

### Security tests

-   Model-supplied merchant IDs are ignored or rejected.
-   Unknown tools cannot execute.
-   Disabled tools cannot execute.
-   Arbitrary SQL is not accepted.
-   Tool arguments cannot bypass merchant scoping.
-   Oversized date ranges and payloads are rejected.
-   Tool errors do not expose secrets or raw sensitive data.

### LLM integration tests

-   Supported question selects the correct tool.
-   Ambiguous question results in clarification.
-   Unsupported question does not trigger an unrelated tool.
-   Tool failure does not produce fabricated numbers.
-   Model explanation preserves the tool result's metric name and
    caveats.

## 18. Open decisions

### Resolved by approved decisions

MI-D001, MI-D002, MI-D005, MI-D006 and MI-D008 approve the P0 analytics
definitions and tool scope. Implement only `get_period_summary`,
`get_expense_summary`, `get_expense_breakdown`, and `compare_periods`.
Use normalized transaction event types `INCOMING`, `REFUND`, and
`REVERSAL`; count successful incoming events by event timestamp; subtract
successful, linked adjustments in their own event periods; exclude failed
and pending records; mark results partial when unknown or unsupported
records are excluded. Use exact Decimal INR amounts with at most two
fractional digits, Asia/Kolkata local calendar dates and half-open UTC
query instants. Expense sums include recorded merchant-entered or
synthetic fixture rows only. Do not expose operating-surplus or cash
tools.

### Still open

1.  Exact external tool/API JSON schemas and error mapping remain subject
    to MI-O006; this document's examples remain illustrative until
    contract transcription is reviewed.
2.  Real-source transaction type/status/timezone mapping requires an
    inspected and approved source under MI-O003.
3.  Maximum execution time and result-size limits remain to be selected.
4.  The selected Ollama tool-calling protocol, audit metadata, and
    retention policy remain subject to their decision-log owners.

Do not enable a tool while its critical business definition or data
dependency remains unresolved.

## 19. Definition of done

-   [ ] Every enabled tool has a stable name and documented purpose.
-   [ ] Every enabled tool has strict input and output schemas.
-   [ ] Merchant identity is injected server-side.
-   [ ] Only approved read-only analytics handlers can execute.
-   [ ] Financial calculations are deterministic and tested.
-   [ ] Disabled or unsupported tools cannot execute.
-   [ ] No arbitrary SQL or code execution is exposed.
-   [ ] Error states are standardised.
-   [ ] Execution and result-size limits are configured.
-   [ ] Contract, calculation, security and LLM integration tests pass.
-   [ ] Tool versions and execution outcomes are observable.
-   [ ] Tool definitions align with MI-JSON-012 and MI-API-013.

## 20. Mandatory instructions for AI coding tools

When implementing these tools:

1.  Read MI-PRD-001 through MI-TOOL-010 before changing tool or
    analytics code.
2.  Treat tool names and schemas as contracts; do not silently rename or
    alter them.
3.  Do not implement tools whose data dependencies or business
    definitions are unresolved.
4.  Do not let the model supply the authoritative merchant ID.
5.  Do not expose unrestricted SQL, database access, shell, filesystem
    or arbitrary code execution.
6.  Use strict input validation and reject unknown fields.
7.  Use parameterised queries and merchant-scoped backend functions.
8.  Use decimal-safe arithmetic for all monetary calculations.
9.  Do not allow the model to calculate or modify financial outputs.
10. Preserve no-data, unavailable and error states distinctly.
11. Keep tool results minimal and avoid exposing raw sensitive
    transaction details.
12. Add contract, calculation, isolation and failure-path tests.
13. Keep the tool registry explicit and small; do not overengineer a
    dynamic tool platform.
14. Align all tool schemas and error codes with the JSON and API
    specifications.
15. If a required definition is missing, stop and request a decision
    rather than inventing one.

------------------------------------------------------------------------

**End of document --- MI-TOOL-010**
