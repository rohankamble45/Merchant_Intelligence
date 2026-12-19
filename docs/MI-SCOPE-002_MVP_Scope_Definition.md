# Paytm Merchant Intelligence --- MVP Scope Definition

**Document ID:** MI-SCOPE-002\
**Version:** 0.1\
**Status:** Draft for team approval\
**Depends on:** MI-PRD-001\
**Product:** Paytm Merchant Intelligence --- Hackathon MVP\
**Team:** Finvision\
**Team members:** Rohan K, Sheetal Pawar\
**Last updated:** 19 December 2026

> **Purpose:** Freeze the boundaries of the first working prototype.
> This document translates the PRD into an executable scope so the
> team---and AI coding tools---do not expand the product during
> implementation without an explicit decision.

------------------------------------------------------------------------

## 1. Scope objective

Build a demonstrable web application that helps one or more demo
merchants understand the financial records available to the application.

The MVP must prove one complete workflow:

1.  Load a controlled merchant dataset.
2.  Display transaction and expense information.
3.  Calculate financial summaries deterministically.
4.  Allow the merchant to add an expense.
5.  Answer a limited set of natural-language questions through Ollama.
6.  Ground every financial answer in approved backend functions.
7.  Clearly communicate missing data and estimates.

The MVP is a prototype. It is not a production Paytm service and must
not imply a live connection to Paytm systems.

## 2. Definition of done

The MVP is considered demonstrable only when all of the following are
true:

-   [ ] A demo merchant can access the web application.
-   [ ] The application loads the approved dataset.
-   [ ] The dashboard shows correct values for the selected period.
-   [ ] The transaction list displays the underlying records.
-   [ ] A merchant can create and view an expense.
-   [ ] Adding an expense updates the relevant dashboard metrics.
-   [ ] The application can compare two supported periods.
-   [ ] The Ollama-backed assistant answers the approved question set.
-   [ ] AI-generated numeric claims match backend tool results.
-   [ ] Unsupported questions receive a clear limitation response.
-   [ ] Merchant-level data access tests pass.
-   [ ] The complete demo journey passes from login through AI response.
-   [ ] Setup instructions allow another team member to run the project
    locally.

A visually complete dashboard without correct calculations and a working
end-to-end journey does not meet the definition of done.

## 3. User and demonstration assumptions

  -----------------------------------------------------------------------
  Item                                MVP decision
  ----------------------------------- -----------------------------------
  Primary user                        Small merchant / shop owner

  Demo persona                        Rajesh, neighbourhood grocery shop
                                      owner

  Client                              Browser-based web application

  Data source                         Synthetic or authorised,
                                      appropriately anonymised sample
                                      data

  AI runtime                          Local Ollama installation

  Initial deployment                  Local development environment;
                                      hosted deployment only if
                                      separately agreed

  Currency                            INR

  Locale/time zone                    TBD; must be fixed before
                                      date-based calculations are
                                      implemented

  Authentication                      Prototype-safe demo authentication;
                                      exact approach TBD

  Merchant count                      Start with one demo merchant;
                                      include a second test merchant for
                                      isolation tests
  -----------------------------------------------------------------------

Do not use real customer or merchant personal/financial data unless the
team has confirmed authority, consent, minimisation and appropriate
protection.

## 4. Feature prioritisation

### 4.1 P0 --- Required for the first working MVP

  ------------------------------------------------------------------------
  Feature ID        Feature           Included behaviour Excluded
                                                         behaviour
  ----------------- ----------------- ------------------ -----------------
  SCOPE-001         Demo access       Sign in to a       Production Paytm
                                      controlled demo    login or OTP
                                      merchant account.  integration.

  SCOPE-002         Dashboard summary Display            Complete
                                      selected-period    accounting or
                                      collections and    audited financial
                                      recorded expenses. statements.

  SCOPE-003         Transaction list  List available     Live payment
                                      transactions with  processing or
                                      date, amount, type transaction
                                      and source.        initiation.

  SCOPE-004         Period filters    Daily, weekly and  Arbitrary
                                      monthly views.     business
                                                         reporting
                                                         builder.

  SCOPE-005         Expense entry     Create and view    Receipt OCR, bank
                                      merchant-entered   statement
                                      expenses.          ingestion or
                                                         automatic expense
                                                         detection.

  SCOPE-006         Expense           Categorise         AI-generated
                    categories        expenses using an  unlimited
                                      agreed fixed       category
                                      category list.     taxonomy.

  SCOPE-007         Expense breakdown Show totals        Full accounting
                                      grouped by         ledger.
                                      category.          

  SCOPE-008         Period comparison Compare selected   Advanced
                                      metrics across two benchmarking
                                      periods.           against other
                                                         merchants.

  SCOPE-009         AI assistant      Answer approved    General-purpose
                                      financial          chatbot or
                                      questions through  open-ended
                                      controlled backend financial
                                      tools.             adviser.

  SCOPE-010         Data labels       Distinguish        Presenting
                                      transaction data,  estimates as
                                      merchant-entered   verified actuals.
                                      data and           
                                      estimates.         

  SCOPE-011         Access control    Enforce            Production
                                      merchant-level     identity
                                      data isolation in  federation or
                                      backend.           enterprise IAM.
  ------------------------------------------------------------------------

### 4.2 P1 --- Add only after all P0 acceptance tests pass

  -----------------------------------------------------------------------
  Feature ID              Feature                 Entry condition
  ----------------------- ----------------------- -----------------------
  SCOPE-101               Cash-flow trend chart   Dashboard calculations
                                                  and date boundaries are
                                                  tested.

  SCOPE-102               Repeat-customer insight Dataset has a suitable
                                                  stable identifier and
                                                  use is approved.

  SCOPE-103               Basic cash-flow         Historical data is
                          forecast                sufficient and
                                                  method/limitations are
                                                  documented.

  SCOPE-104               Summary export          Exported values match
                                                  the dashboard and
                                                  include period/data
                                                  labels.
  -----------------------------------------------------------------------

P1 features must not delay the working P0 demonstration.

### 4.3 Explicitly out of scope

The following are not part of this MVP:

-   Live Paytm production APIs, merchant onboarding or payment
    collection.
-   Reading transactions from other UPI applications without an
    authorised source.
-   Automatically detecting cash sales or cash expenses.
-   Inventory management, stock valuation or supplier management.
-   GST calculation, filing or tax advice.
-   Full double-entry accounting or audited profit-and-loss statements.
-   Credit scoring, lending decisions or loan offers.
-   Insurance products or insurance distribution.
-   Automatic access to bank accounts.
-   Unrestricted SQL generation or execution by the LLM.
-   Model fine-tuning or training a custom foundation model.
-   Multi-language voice assistant.
-   Native Android/iOS applications.
-   Production-grade high availability, disaster recovery or
    enterprise-scale infrastructure.
-   Public launch or claims of production readiness.

## 5. Screens included in the MVP

  -----------------------------------------------------------------------
  Screen ID               Screen                  Required elements
  ----------------------- ----------------------- -----------------------
  UI-001                  Sign-in / demo access   Demo login flow and
                                                  clear error state.

  UI-002                  Dashboard               Period selector,
                                                  collections, recorded
                                                  expenses, labelled
                                                  estimate if supported,
                                                  category summary.

  UI-003                  Transactions            Transaction table,
                                                  date/type filters,
                                                  empty state.

  UI-004                  Add expense             Amount, date, category,
                                                  optional description,
                                                  validation messages.

  UI-005                  Expense history         Recorded expenses,
                                                  category and date
                                                  information.

  UI-006                  AI assistant            Question input, answer,
                                                  period/context,
                                                  unavailable-data
                                                  response and error
                                                  state.
  -----------------------------------------------------------------------

The exact layout, responsive breakpoints, typography and component
behaviour will be defined in `UI_UX_SPECIFICATION.md`.

## 6. Supported AI question catalogue

The first release must answer a bounded catalogue. It must not pretend
to understand every financial question.

  --------------------------------------------------------------------------
  Question ID       Example merchant  Required backend  Expected behaviour
                    question          capability        
  ----------------- ----------------- ----------------- --------------------
  AIQ-001           How much did I    Period collection Return the
                    collect this      summary           calculated amount
                    month?                              and period.

  AIQ-002           How much did I    Period expense    Return recorded
                    record as         summary           expenses, not
                    expenses this                       assumed total
                    month?                              expenses.

  AIQ-003           What were my      Expense category  Rank categories from
                    biggest expense   breakdown         returned values.
                    categories?                         

  AIQ-004           Why did my        Two-period        Identify categories
                    expenses          expense           contributing to the
                    increase?         comparison        increase/decrease.

  AIQ-005           Compare this      Period comparison Compare only
                    month with last                     supported metrics
                    month.                              and state periods.

  AIQ-006           What is my        Defined           Return only if
                    estimated         revenue/expense   required inputs
                    operating         calculation       exist; label as
                    surplus?                            estimate.

  AIQ-007           How much cash did Cash-sales        If no cash-sales
                    I collect?        records           records exist, state
                                                        that cash sales are
                                                        not recorded.

  AIQ-008           What will my      Forecast          If forecast is not
                    collections be    function, if P1   implemented or data
                    next month?       enabled           is insufficient, say
                                                        so.
  --------------------------------------------------------------------------

### 6.1 Unsupported question behaviour

For questions outside the approved catalogue, the assistant must: -
State that the requested information is not currently supported or
available. - Avoid inventing an answer. - Ask a concise clarification
question only when the intent can reasonably be supported. - Never claim
to have checked an external account, bank, payment app or live Paytm
system unless a real authorised integration exists.

## 7. Data scope

The MVP dataset must be sufficient to demonstrate:

-   At least one merchant profile.
-   Incoming and outgoing transaction examples, where applicable.
-   Multiple transaction dates across at least two reporting periods.
-   Multiple expense categories.
-   Refund/reversal examples if those cases are included in the
    calculation rules.
-   A second merchant fixture for access-isolation tests.

The dataset schema, field definitions, validation rules, generation
method and quality checks belong in: - `DATASET_SPECIFICATION.md` -
`DATA_DICTIONARY.md`

**Do not create or alter dataset columns ad hoc while implementing
features.** Propose a schema change, update the data documents and
obtain approval first.

## 8. Financial calculation boundaries

The MVP may display: - Total eligible incoming collections from the
supplied transaction records. - Total recorded expenses. - Expense
category totals. - Period-over-period differences. - An estimated
operating surplus only when the team has defined the revenue and expense
inputs.

The MVP must not label any of the following as actual profit: -
Collections minus only the expenses entered so far. - UPI collections
alone. - A forecast. - A calculation that excludes known missing cost
categories.

Every metric must have: 1. A documented definition. 2. A backend
implementation. 3. A test fixture with an expected result. 4. A UI label
that communicates its source and limitations.

## 9. Technical boundaries

  -----------------------------------------------------------------------
  Area                                MVP boundary
  ----------------------------------- -----------------------------------
  Frontend                            Web app only.

  Backend                             One application backend with
                                      separated modules.

  Architecture                        Modular monolith unless an approved
                                      ADR changes it.

  Database                            Relational database; final choice
                                      and schema in technical documents.

  AI runtime                          Ollama local inference; model
                                      selection documented separately.

  AI access                           Approved backend tools only.

  Financial calculations              Deterministic backend functions.

  Data                                Synthetic/approved sample data.

  Deployment                          Local-first; no production
                                      integration assumed.

  Observability                       Basic structured application logs
                                      and request/error identifiers.
  -----------------------------------------------------------------------

The technology stack must be confirmed in `SYSTEM_ARCHITECTURE.md` and
recorded in an Architecture Decision Record. AI coding tools must not
independently replace it.

## 10. Dependencies and entry criteria

Development of the corresponding feature may begin only when its inputs
are approved.

  -----------------------------------------------------------------------
  Workstream                          Required inputs
  ----------------------------------- -----------------------------------
  Dataset                             Dataset specification, data
                                      dictionary, sample fixture and
                                      expected values.

  Data processing                     Agreed transaction semantics,
                                      category mapping and calculation
                                      definitions.

  Database                            Approved logical schema and
                                      constraints.

  Ollama / LLM                        Confirmed Ollama availability,
                                      selected model identifier and local
                                      inference test.

  JSON contracts                      Agreed domain objects and
                                      validation rules.

  API                                 Approved endpoint list,
                                      request/response schemas and error
                                      format.

  Web app                             Approved user journeys, screen
                                      specification and API contracts.

  Testing                             Acceptance criteria, deterministic
                                      fixtures and AI evaluation cases.
  -----------------------------------------------------------------------

## 11. Workstream exit criteria

  -----------------------------------------------------------------------
  Workstream                          Exit criteria
  ----------------------------------- -----------------------------------
  Dataset                             Dataset validates against the
                                      schema; quality report and expected
                                      aggregates are available.

  Data processing                     Transformation is repeatable and
                                      produces expected outputs.

  Database                            Migrations apply cleanly;
                                      constraints and merchant isolation
                                      tests pass.

  Ollama / LLM                        Model responds locally;
                                      tool-calling/orchestration path is
                                      tested; unsupported questions are
                                      handled.

  JSON                                Valid and invalid examples pass
                                      schema validation tests.

  APIs                                Endpoints match the contract and
                                      pass authentication, authorisation
                                      and functional tests.

  Web app                             All P0 screens complete the agreed
                                      journeys against the real backend.

  Integration                         End-to-end demo and critical test
                                      suite pass.
  -----------------------------------------------------------------------

## 12. Scope change process

Any request that adds, removes or changes a feature must be recorded
before implementation.

  ---------------------------------------------------------------------------------------
  Change ID       Requested   Reason     Effort/impact   Priority   Decision   Approver
                  change                                                       
  --------------- ----------- ---------- --------------- ---------- ---------- ----------
  SCOPE-CHG-001   TBD         TBD        TBD             TBD        Pending    TBD

  ---------------------------------------------------------------------------------------

A change is not approved merely because an AI coding tool suggests it.

## 13. AI coding assistant rules

Use these rules in every feature-level coding prompt:

> Implement only the scope defined in `MI-SCOPE-002` and the relevant
> approved requirement IDs in `MI-PRD-001`. Do not add features,
> dependencies, endpoints, fields, calculations or integrations outside
> the approved scope. If a task requires an out-of-scope capability or
> an unresolved decision, stop and report the dependency. Do not
> silently expand scope. After implementation, report requirement IDs
> completed, files changed, tests run, results and any deviations.

## 14. Approval checklist

-   [ ] P0 features are agreed and achievable within the hackathon
    timeline.
-   [ ] P1 features are explicitly optional.
-   [ ] Out-of-scope capabilities are understood by the team.
-   [ ] The demo scenario is agreed.
-   [ ] Dataset requirements are accepted.
-   [ ] AI question catalogue is accepted.
-   [ ] Financial calculation boundaries are accepted.
-   [ ] Technical boundaries are accepted.
-   [ ] Workstream owners and dependencies are identified.

------------------------------------------------------------------------

**End of document --- MI-SCOPE-002**
