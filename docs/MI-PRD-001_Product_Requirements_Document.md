# Paytm Merchant Intelligence --- Product Requirements Document (PRD)

**Document ID:** MI-PRD-001\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence --- Hackathon MVP\
**Team:** Finvision\
**Team members:** Rohan K, Sheetal Pawar\
**Theme:** Payments --- Merchant Financial Intelligence\
**Last updated:** 19 December 2026

> **Source-of-truth rule:** This document defines the product
> requirements. AI coding tools must not invent requirements, business
> rules, data fields, integrations or calculations. Missing decisions
> are marked `TBD`; ask for clarification before implementation.

## 1. Executive summary

Paytm Merchant Intelligence is a prototype financial-insight application
for small merchants. It turns available payment transactions and
merchant-entered records into understandable summaries, expense insights
and answers to supported natural-language questions.

The MVP must distinguish observed payment data, merchant-entered data
and calculated estimates. Payment history alone is not a complete
accounting record.

**Core promise:** Turn available merchant records into understandable,
traceable financial insights.

## 2. Problem statement

Small merchants may know how much money they collected but lack a
consolidated view of: - Collections over a selected period. - Recorded
expenses and expense categories. - Changes in collections and expenses
over time. - What can reasonably be estimated from the available
records. - Which business information is missing.

The product must not imply that it can see cash sales, competitor UPI
transactions, inventory costs or unrecorded expenses unless those
records are explicitly supplied through an authorised source.

## 3. Product objective

Deliver a working prototype that allows a demo merchant to: 1. View a
summary of available payment transactions. 2. Filter transactions by
date range and type. 3. Record and review business expenses. 4. View
deterministic category and period summaries. 5. Ask supported questions
through an AI assistant. 6. Receive explanations grounded in
backend-calculated results. 7. See when information is missing,
estimated or unavailable.

## 4. Target user and persona

**Primary persona:** Rajesh, owner of a neighbourhood grocery shop.

**Needs:** Understand collections, record cash and other business
expenses, identify expense changes and ask questions without needing
spreadsheet skills.

**Current alternatives:** Payment history, notebooks, calculators and
spreadsheets.

This persona is illustrative, not a claim about every merchant.

## 5. MVP scope

### 5.1 Must have --- P0

  -----------------------------------------------------------------------
  ID                      Capability              MVP behaviour
  ----------------------- ----------------------- -----------------------
  P0-01                   Demo access             Controlled demo
                                                  merchant can sign in
                                                  using the agreed
                                                  prototype
                                                  authentication method.

  P0-02                   Dashboard               Show collections and
                                                  recorded expenses for a
                                                  selected period.

  P0-03                   Transaction list        Show available
                                                  transactions with date,
                                                  amount, type and
                                                  source.

  P0-04                   Date filters            Support daily, weekly
                                                  and monthly views with
                                                  defined date
                                                  boundaries.

  P0-05                   Expense entry           Merchant can add, view
                                                  and categorise an
                                                  expense.

  P0-06                   Expense breakdown       Show recorded expenses
                                                  grouped by category.

  P0-07                   Period comparison       Compare supported
                                                  metrics across two
                                                  periods.

  P0-08                   AI assistant            Answer a bounded set of
                                                  questions using
                                                  approved backend
                                                  functions.

  P0-09                   Data provenance         Label
                                                  transaction-derived
                                                  values,
                                                  merchant-entered values
                                                  and estimates
                                                  distinctly.

  P0-10                   Merchant isolation      A merchant can access
                                                  only records belonging
                                                  to their authenticated
                                                  identity.
  -----------------------------------------------------------------------

### 5.2 Should have --- P1

-   Basic cash-flow trend visualisation.
-   Repeat-customer metrics only if the dataset contains a suitable
    permitted identifier.
-   Basic historical forecast, clearly labelled as an estimate.
-   Export of a summary for the demo.

### 5.3 Out of scope

-   Live Paytm production integration.
-   Unauthorised access to competing UPI transactions.
-   Automatic visibility into cash sales or cash expenses.
-   GST filing or tax advice.
-   Full accounting, inventory or payroll.
-   Credit scoring, loan approval or lending.
-   Insurance distribution.
-   Guaranteed profit calculations.
-   Autonomous AI-generated SQL or unrestricted database access.
-   Production-scale multi-tenant infrastructure.

Any scope change must be recorded and approved.

## 6. Core user journeys

### Journey A --- View financial overview

1.  Merchant opens the web application and signs in.
2.  Dashboard requests the merchant's permitted records.
3.  Merchant selects a period.
4.  Backend calculates the summary.
5.  UI displays values with the selected date range and data-source
    labels.

**Failure states:** No records; invalid date range; API unavailable;
session expired.

### Journey B --- Record an expense

1.  Merchant opens the expense form.
2.  Enters amount, date, category and optional description.
3.  Frontend performs basic validation.
4.  Backend validates the authenticated merchant and input.
5.  Expense is saved.
6.  Dashboard refreshes using backend calculations.

**Failure states:** Invalid amount; missing category; invalid date; save
failure.

### Journey C --- Ask the AI assistant

1.  Merchant submits a question.
2.  Backend identifies whether it maps to a supported intent.
3.  Assistant selects an approved backend tool or asks for
    clarification.
4.  Backend authorises the merchant, retrieves records and calculates
    results.
5.  LLM receives only the minimum structured result required.
6.  Response is returned with period and data limitations.

**Failure states:** Unsupported question; insufficient data; tool
failure; model unavailable; invalid model response.

## 7. Functional requirements

  -------------------------------------------------------------------------------
  ID                      Requirement                     Priority
  ----------------------- ------------------------------- -----------------------
  FR-001                  Identify merchant from trusted  P0
                          server-side authentication      
                          context, not a client-supplied  
                          merchant ID alone.              

  FR-002                  Return only transactions        P0
                          authorised for the              
                          authenticated merchant.         

  FR-003                  Display collections for a       P0
                          supported period.               

  FR-004                  Display recorded expenses for a P0
                          supported period.               

  FR-005                  Allow expense creation with     P0
                          amount, date and category.      

  FR-006                  Validate amounts as positive    P0
                          decimal values with INR         
                          currency semantics.             

  FR-007                  Group recorded expenses by      P0
                          category.                       

  FR-008                  Compare supported metrics       P0
                          across two periods.             

  FR-009                  Expose a finite set of approved P0
                          analytics functions to the AI   
                          assistant.                      

  FR-010                  Prevent the AI assistant from   P0
                          inventing figures or claiming   
                          access to unavailable data.     

  FR-011                  Distinguish                     P0
                          transaction-derived,            
                          merchant-entered and estimated  
                          values in the UI.               

  FR-012                  Return an explicit              P0
                          unavailable/insufficient-data   
                          response when records do not    
                          support an answer.              

  FR-013                  Log operational events without  P0
                          unnecessary sensitive data.     

  FR-014                  Show repeat-customer metrics    P1
                          only when a suitable identifier 
                          is available and approved.      

  FR-015                  Provide a basic historical      P1
                          forecast with documented        
                          assumptions and estimate        
                          labels.                         
  -------------------------------------------------------------------------------

## 8. Business definitions and calculation rules

These definitions must be implemented in backend code and tested. The
LLM must not calculate or redefine them.

  -----------------------------------------------------------------------
  Term                                MVP definition
  ----------------------------------- -----------------------------------
  Collection                          Sum of eligible incoming payment
                                      transactions in the selected
                                      period, after documented treatment
                                      of refunds and reversals.

  Refund/reversal                     A separately represented
                                      transaction type; exact inclusion
                                      and exclusion rules must be agreed
                                      before implementation.

  Recorded expense                    An expense entered by the merchant
                                      or imported from an explicitly
                                      defined source.

  Recorded cash sale                  A sale explicitly entered by the
                                      merchant; never inferred from
                                      payment transactions.

  Recorded revenue                    A labelled sum of revenue sources
                                      actually captured by the
                                      application.

  Operating surplus estimate          Recorded revenue minus the expense
                                      types included in the calculation.
                                      It is not guaranteed net profit.

  Repeat customer                     An identifier observed in more than
                                      one eligible transaction in the
                                      defined period. Do not infer
                                      identity from names or phone
                                      numbers without approval.

  Forecast                            An estimate derived from historical
                                      records using a documented method;
                                      never a guarantee.
  -----------------------------------------------------------------------

**Decisions required before coding:** - Treatment of refunds, reversals,
failed and pending transactions. - Whether cash sales are included in
the first dataset. - Expense categories included in operating surplus. -
Time zone and day/week/month boundaries. - Whether repeat-customer
analysis remains P1.

## 9. Non-functional requirements

  -----------------------------------------------------------------------
  ID                      Area                    Requirement
  ----------------------- ----------------------- -----------------------
  NFR-001                 Security                Enforce server-side
                                                  authentication and
                                                  merchant-level
                                                  authorisation on every
                                                  data access.

  NFR-002                 Privacy                 Use synthetic data by
                                                  default; real data must
                                                  be authorised and
                                                  appropriately
                                                  anonymised.

  NFR-003                 Accuracy                Calculate financial
                                                  totals in backend code
                                                  using decimal
                                                  arithmetic.

  NFR-004                 Traceability            Every metric must have
                                                  a documented
                                                  definition, source and
                                                  calculation.

  NFR-005                 Reliability             Handle errors
                                                  explicitly; never
                                                  display fabricated
                                                  fallback values.

  NFR-006                 Performance             Set response-time
                                                  targets after
                                                  environment and dataset
                                                  size are confirmed.

  NFR-007                 Maintainability         Separate API, business
                                                  logic, data access and
                                                  AI orchestration.

  NFR-008                 Testability             Automate tests for
                                                  calculations,
                                                  authorisation and AI
                                                  tool behaviour.

  NFR-009                 Observability           Log request IDs, error
                                                  categories and tool
                                                  outcomes without
                                                  exposing secrets.

  NFR-010                 Usability               Support common laptop
                                                  and mobile viewport
                                                  sizes.
  -----------------------------------------------------------------------

## 10. AI-specific constraints

1.  The LLM is an explanation and interaction layer, not the financial
    system of record.
2.  Financial totals and comparisons must come from deterministic
    backend functions.
3.  The model must not have database credentials or unrestricted SQL
    execution.
4.  Merchant identity must come from trusted server-side authentication
    context.
5.  The model receives only the minimum data required to answer.
6.  If a tool returns no data, the assistant must say the information is
    unavailable.
7.  The assistant must distinguish transaction records, merchant-entered
    records and estimates.
8.  The assistant must not provide tax, investment, lending or
    guaranteed business-outcome advice.
9.  Record model name/version, prompt version and tool version for
    evaluation.
10. Treat model output as untrusted and validate it before display or
    downstream use.

## 11. Prototype success metrics

These are proposed acceptance targets, not claims of achieved
performance.

  -------------------------------------------------------------------------
  Metric                              Proposed target Measurement
  ---------------------- ---------------------------- ---------------------
  Dashboard correctness         100% on test fixtures Compare API output
                                                      with independently
                                                      calculated expected
                                                      totals.

  Merchant isolation                        100% pass Automated
                                                      cross-merchant access
                                                      tests.

  Expense workflow        All critical scenarios pass Create, retrieve and
                                                      reflect expense in
                                                      summary.

  AI numerical                 100% on evaluation set Every numeric claim
  groundedness                                        matches tool output.

  Unsupported-question         100% on evaluation set Assistant refuses or
  handling                                            asks for
                                                      clarification
                                                      appropriately.

  Core user journey           All critical paths pass End-to-end tests from
                                                      login to AI response.
  -------------------------------------------------------------------------

## 12. Assumptions and constraints

### Assumptions

-   The prototype can use a synthetic merchant dataset.
-   One demo merchant journey is sufficient for the first demonstration.
-   Ollama is installed locally; model name, version, context window and
    machine capacity are not yet confirmed.
-   The first client is a web application.
-   Backend code owns business rules and calculations.

### Constraints and unknowns

-   No confirmed access to Paytm internal APIs.
-   No confirmed production authentication or payment-data integration.
-   Local LLM hardware capacity is unknown.
-   Final frameworks and deployment environment require team
    confirmation.
-   Privacy and retention settings must be decided before using
    non-synthetic data.

## 13. Dependencies

-   Approved sample dataset and data dictionary.
-   Agreed business definitions.
-   Database schema.
-   API contract.
-   Ollama model selection and local inference test.
-   Frontend wireframes.
-   Automated test fixtures and expected results.

## 14. PRD approval checklist

-   [ ] Team agrees on P0 and out-of-scope features.
-   [ ] Primary user journeys are accepted.
-   [ ] Every P0 requirement has an observable acceptance test.
-   [ ] Financial terms and calculation rules are defined.
-   [ ] Blocking unknowns are resolved or explicitly deferred.
-   [ ] Prototype data source is confirmed.
-   [ ] First demo scenario is agreed.

## 15. Change control

Any change to scope, calculation definitions, data fields or AI
capabilities must be recorded before implementation.

  Change ID   Date   Requested change   Reason   Impact   Approved by
  ----------- ------ ------------------ -------- -------- -------------
  CHG-001     TBD    TBD                TBD      TBD      TBD

## 16. Mandatory instruction for AI coding tools

> Treat this PRD and approved technical documents as the source of
> truth. Do not invent requirements, business rules, API endpoints,
> database fields, integrations, calculations or security behaviour. If
> a required detail is missing or contradictory, stop and ask a
> question. Before coding, identify the requirement IDs being
> implemented. After coding, list files changed, tests run, results,
> assumptions and deviations. Do not silently modify project
> documentation.

------------------------------------------------------------------------

**End of document --- MI-PRD-001**
