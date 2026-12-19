# Merchant Intelligence --- User Journeys

  -----------------------------------------------------------------------
  Field                               Value
  ----------------------------------- -----------------------------------
  Document ID                         MI-JOURNEY-003

  Version                             0.1

  Status                              Draft for team review

  Product                             Paytm Merchant Intelligence

  Team                                Finvision

  Team members                        Rohan K, Sheetal Pawar

  Date                                19 December 2026

  Depends on                          MI-PRD-001 --- Product Requirements
                                      Document; MI-SCOPE-002 --- MVP
                                      Scope Definition
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 1. Purpose

This document describes the expected user journeys for the Merchant
Intelligence MVP. It defines:

-   Who initiates each journey.
-   What the merchant does.
-   How the application should respond.
-   The expected system and AI behaviour.
-   Alternate, empty, and failure paths.
-   Testable acceptance criteria.

These journeys are the behavioural reference for implementation. They do
not replace the detailed screen layouts in `UI_UX_SPECIFICATION.md`,
data contracts in the dataset and JSON specifications, or endpoint
definitions in `API_SPECIFICATION.md`.

If a journey conflicts with the approved PRD or MVP scope, the PRD and
MVP scope take precedence. Do not silently add functionality to resolve
a gap; record it as an open decision.

## 2. Product and implementation boundaries

The MVP is a browser-based prototype for a small merchant. It uses
synthetic or authorised anonymised transaction data, manually recorded
expenses, a backend that owns financial calculations, and a locally
running Ollama model for natural-language explanations.

The following boundaries apply to every journey:

1.  The backend is the source of truth for financial values.
2.  The LLM must not calculate totals, balances, percentages, or
    comparisons itself.
3.  The LLM may only use approved backend analytics functions and the
    data returned by them.
4.  The application must not imply access to cash transactions, other
    UPI apps, bank accounts, or live Paytm systems unless that data is
    explicitly supplied through an approved source.
5.  Observed transaction data, merchant-entered expenses, and estimates
    must be distinguishable.
6.  Merchant identity and data access must be enforced by the backend,
    not trusted from client-supplied identifiers.
7.  If required data is missing, the application must communicate the
    limitation rather than invent a value.

## 3. Actors and responsibilities

  -----------------------------------------------------------------------
  Actor                   Responsibility          Must not do
  ----------------------- ----------------------- -----------------------
  Merchant                Views business          Access another
                          activity, filters       merchant's records
                          records, enters         
                          expenses, asks          
                          questions               

  Web application         Presents screens,       Calculate authoritative
                          collects input,         financial metrics in
                          displays validated      the browser
                          backend responses       

  Backend API             Authenticates or        Trust merchant identity
                          establishes demo        supplied without
                          context, validates      validation
                          requests, enforces      
                          merchant scope,         
                          performs calculations,  
                          stores expenses         

  Database                Stores the approved     Mix records across
                          transaction, merchant,  merchants
                          and expense records     

  Ollama / LLM            Interprets a supported  Execute arbitrary SQL
                          question and explains   or invent missing
                          approved tool results   business data

  Demo operator           Loads or resets         Change business rules
                          approved demo fixtures  without team approval
                          and verifies the        
                          prototype               
  -----------------------------------------------------------------------

## 4. End-to-end journey map

``` text
Open application
      |
      v
Enter approved demo access
      |
      v
Load merchant dashboard
      |
      +------> Filter reporting period
      |
      +------> Open transaction list
      |
      +------> Record a business expense
      |              |
      |              v
      |        Validate and save expense
      |
      +------> Review expense breakdown
      |
      +------> Compare reporting periods
      |
      +------> Ask AI financial assistant
                     |
                     v
             Validate supported intent
                     |
                     v
             Call approved backend function
                     |
                     v
             Return structured result
                     |
                     v
             LLM explains result with limitations
```

A failure at any step must produce a clear state and a safe recovery
path. A failed request must not be presented as a successful save or a
valid financial result.

## 5. Journey A --- Enter the demo application

**Journey ID:** JRN-001\
**Priority:** P0

### Goal

Allow the demo merchant to enter the application and view only the
merchant context assigned to the session.

### Preconditions

-   The application is running.
-   A demo merchant fixture exists.
-   The approved demo access mechanism has been configured.
-   The backend can resolve the session to a merchant.

### Main flow

1.  Merchant opens the application.
2.  Application displays the approved demo access screen.
3.  Merchant completes the configured access step.
4.  Web application sends the access request to the backend.
5.  Backend validates the access mechanism and resolves the merchant
    identity.
6.  Backend establishes the session or demo context.
7.  Application loads the dashboard for that merchant.
8.  Dashboard displays the selected default reporting period and its
    data status.

### Alternate and failure paths

-   **Invalid access:** show a clear error; do not reveal whether
    another merchant account exists.
-   **Backend unavailable:** show a retry option and do not display
    stale data as current.
-   **No merchant fixture:** show a controlled setup/data-unavailable
    state; do not create an unapproved merchant automatically.
-   **Expired session:** request demo access again and preserve no
    privileged client-side state.

### Acceptance criteria

-   AC-001: A valid demo access attempt resolves to exactly one
    configured merchant context.
-   AC-002: An invalid access attempt does not expose merchant data.
-   AC-003: Dashboard data is requested only after the backend
    establishes the merchant context.
-   AC-004: The client cannot switch merchant context by editing a
    request parameter.

**Open decision:** Exact demo access mechanism and session strategy must
be approved before implementation.

## 6. Journey B --- View dashboard and change reporting period

**Journey ID:** JRN-002\
**Priority:** P0

### Goal

Give the merchant a concise view of collections and recorded expenses
for a selected reporting period.

### Preconditions

-   Merchant has a valid session.
-   The merchant has transaction and/or expense records, or the system
    can return a valid empty state.
-   Reporting period definitions are agreed and consistently applied by
    the backend.

### Main flow

1.  Merchant lands on the dashboard.
2.  Application loads the default reporting period.
3.  Backend returns the dashboard summary for the authenticated
    merchant.
4.  Application displays the available metrics and their labels.
5.  Merchant selects another supported period, such as week or month.
6.  Application requests the summary for the selected period.
7.  Backend validates the period and returns recalculated values.
8.  Application updates all relevant dashboard cards and charts
    together.

### Display rules

-   Use the approved business definitions from the PRD.
-   Label collections as payment collections, not total business
    revenue, unless the data definition supports that claim.
-   Label expenses as recorded expenses when they come from
    merchant-entered records.
-   Do not label collections minus recorded expenses as actual profit.
-   Show an explicit no-data state when the selected period has no
    records.
-   Display the reporting period and currency clearly.

### Alternate and failure paths

-   **No records in period:** show zero or no-data according to the
    approved UI and metric contract; do not imply that the merchant had
    no business activity outside the available dataset.
-   **Partial data:** identify which data is available and which is
    missing.
-   **Invalid period:** reject the request and retain the last valid
    period.
-   **Network/API failure:** show an error and allow retry; do not mix
    values from different periods.
-   **Slow response:** show a loading state and prevent misleading
    partial updates.

### Acceptance criteria

-   AC-005: Dashboard metrics are scoped to the authenticated merchant.
-   AC-006: Changing the period refreshes all period-dependent metrics
    consistently.
-   AC-007: The selected period is visible to the merchant.
-   AC-008: Missing data is not silently represented as a verified zero.
-   AC-009: Financial figures displayed by the UI originate from backend
    responses.

## 7. Journey C --- Browse transactions

**Journey ID:** JRN-003\
**Priority:** P0

### Goal

Allow the merchant to inspect the transaction records available in the
demo dataset.

### Preconditions

-   Merchant has a valid session.
-   Transaction records may or may not exist for the selected period.

### Main flow

1.  Merchant opens the Transactions screen.
2.  Application requests the transaction list for the authenticated
    merchant.
3.  Backend returns records within the approved query scope.
4.  Application displays the available transaction fields, such as date,
    amount, status, and payment reference where present in the approved
    data model.
5.  Merchant changes an available filter, such as reporting period.
6.  Application requests the filtered records.
7.  Application displays the resulting list and record count where
    supported.

### Alternate and failure paths

-   **No transactions:** show an empty state that explains no matching
    records were found for the selected filter.
-   **No records in the dataset:** explain that demo transaction data
    has not been loaded.
-   **Invalid filter:** reject or reset to the last valid filter.
-   **API failure:** show an error and retry action.
-   **Large result set:** use pagination or another approved bounded
    retrieval approach; do not download an unbounded transaction history
    by default.

### Acceptance criteria

-   AC-010: Every returned transaction belongs to the authenticated
    merchant.
-   AC-011: Filters are applied consistently by the backend.
-   AC-012: The UI distinguishes an empty result from a failed request.
-   AC-013: The UI does not fabricate missing transaction attributes.

**Scope note:** Transaction editing, deletion, refunds, and dispute
workflows are not included unless separately approved.

## 8. Journey D --- Record a business expense

**Journey ID:** JRN-004\
**Priority:** P0

### Goal

Allow the merchant to manually record an expense so that the application
can include it in recorded-expense summaries.

### Preconditions

-   Merchant has a valid session.
-   The approved expense category list is available.
-   Expense fields and validation rules have been defined.

### Main flow

1.  Merchant opens the Add Expense screen or action.
2.  Application displays the approved expense form.
3.  Merchant enters the required details, such as amount, date,
    category, and description if those fields are approved.
4.  Merchant submits the form.
5.  Client performs basic input validation for usability.
6.  Backend validates the payload, merchant context, amount, date, and
    category.
7.  Backend stores the expense against the authenticated merchant.
8.  Backend returns the saved expense record.
9.  Application confirms the save and refreshes the relevant expense
    summary.

### Validation rules

-   Amount must be a valid positive monetary value within approved
    limits.
-   Currency must follow the MVP currency decision.
-   Date must be valid and must follow the agreed date/time handling
    rules.
-   Category must match an approved category identifier.
-   Required fields must not be blank.
-   The backend must not accept a merchant identifier from the form as
    proof of ownership.
-   Repeated submission must not create duplicate expenses because of a
    retry. The implementation should use an approved idempotency or
    duplicate-submission strategy.

### Alternate and failure paths

-   **Missing required field:** show field-level validation and do not
    submit.
-   **Invalid amount/date/category:** explain the validation issue; do
    not save.
-   **Backend validation failure:** show the returned actionable error.
-   **Network failure after submit:** do not claim success. The client
    should safely determine whether the request was committed before
    allowing a retry, using the approved idempotency strategy.
-   **Save succeeds but summary refresh fails:** show that the expense
    was saved and that the summary could not be refreshed; provide a
    retry for the summary.
-   **Duplicate submission:** prevent duplicate records according to the
    approved strategy.

### Acceptance criteria

-   AC-014: A valid expense is stored against the authenticated
    merchant.
-   AC-015: Invalid expense data is rejected by the backend.
-   AC-016: The application confirms success only after receiving
    backend confirmation.
-   AC-017: A retry does not create duplicate expense records.
-   AC-018: The expense appears in subsequent expense queries for the
    correct period.
-   AC-019: The application labels this data as
    merchant-entered/recorded expense.

**Open decisions:** Required fields, category taxonomy, edit/delete
permissions, maximum amount, and date restrictions require approval.

## 9. Journey E --- Review expense breakdown

**Journey ID:** JRN-005\
**Priority:** P0

### Goal

Help the merchant understand how recorded expenses are distributed
across the approved categories.

### Preconditions

-   Merchant has a valid session.
-   Expense records and category definitions are available, or the
    backend can return an empty result.
-   Expense category aggregation rules are defined.

### Main flow

1.  Merchant opens the expense breakdown section.
2.  Application requests the breakdown for the selected reporting
    period.
3.  Backend aggregates recorded expenses by approved category.
4.  Backend returns category totals and any approved overall total.
5.  Application displays the breakdown and identifies the period.
6.  Merchant changes the period.
7.  Application requests and displays the new breakdown.

### Alternate and failure paths

-   **No expenses:** show a clear empty state; do not invent categories
    or values.
-   **Uncategorised expenses:** display them under an approved
    uncategorised label or return a data-quality warning, depending on
    the data contract.
-   **Aggregation failure:** show an error and retry option.
-   **Partial category metadata:** show a safe fallback label without
    changing the underlying category identifier.

### Acceptance criteria

-   AC-020: Category totals are calculated by the backend.
-   AC-021: The sum of category totals reconciles with the backend's
    included expense total under the approved inclusion rules.
-   AC-022: The selected reporting period is visible.
-   AC-023: The UI identifies the figures as recorded expenses.

## 10. Journey F --- Compare reporting periods

**Journey ID:** JRN-006\
**Priority:** P0

### Goal

Help the merchant understand how collections or recorded expenses
changed between two supported periods.

### Preconditions

-   Merchant has a valid session.
-   The comparison periods and comparison rules are supported by the
    backend.
-   The system can identify missing or incomplete period data.

### Main flow

1.  Merchant opens the comparison section.
2.  Application displays the default comparison periods.
3.  Merchant selects or confirms the periods to compare.
4.  Application requests the comparison from the backend.
5.  Backend calculates each period's metric and the absolute/percentage
    change where mathematically valid.
6.  Backend returns the structured comparison.
7.  Application displays both periods, values, and the
    direction/magnitude of change.
8.  Application labels the metric and notes any data limitations.

### Comparison rules

-   The backend performs all arithmetic.
-   Periods must be clearly identified and use consistent boundaries.
-   Percentage change must not be fabricated when the baseline is zero
    or unavailable.
-   The application must not describe correlation as a cause.
-   A comparison of recorded expenses must not be presented as a
    comparison of all business costs unless all relevant costs are
    represented.

### Alternate and failure paths

-   **No baseline data:** show that percentage change is unavailable.
-   **One period has no records:** distinguish missing records from a
    verified zero, according to the approved data contract.
-   **Unequal or unsupported periods:** reject or explain the
    limitation.
-   **Backend failure:** show an error without displaying stale
    comparison values as current.

### Acceptance criteria

-   AC-024: Both comparison periods are explicitly identified.
-   AC-025: Absolute and percentage changes are sourced from backend
    calculations.
-   AC-026: Percentage change is shown only when its denominator is
    valid.
-   AC-027: The UI does not claim a cause for a change unless the
    evidence supports it.

## 11. Journey G --- Ask the AI financial assistant a supported question

**Journey ID:** JRN-007\
**Priority:** P0

### Goal

Allow the merchant to ask a supported question in natural language and
receive an explanation grounded in backend analytics.

### Preconditions

-   Merchant has a valid session.
-   Ollama is running and the configured model is available.
-   The backend exposes the approved analytics functions.
-   The question can be answered from the available transaction and/or
    expense data.

### Supported question examples

The MVP question catalogue includes:

1.  How much did I collect this month?
2.  How much have I recorded as expenses this month?
3.  Which expense categories are highest?
4.  How do my expenses compare with the previous month?
5.  Have my recorded expenses increased?
6.  What is my estimated operating surplus based on the available
    records?
7.  How much cash collection have I recorded? (Only if cash entries are
    present in the approved dataset.)
8.  What might my collections look like next month? (P1; only if
    forecasting is approved and available.)

### Main flow

1.  Merchant opens the AI Assistant.
2.  Application explains that answers are based on available business
    records.
3.  Merchant enters a question.
4.  Application sends the question with the established session context
    to the backend.
5.  Backend validates the session and resolves merchant scope.
6.  Backend classifies the request against the supported intent/tool
    catalogue.
7.  Backend invokes only the approved analytics function required for
    the question.
8.  Analytics function retrieves and calculates the relevant values.
9.  Backend validates the structured result and its provenance.
10. Backend passes the approved result to the configured LLM for
    explanation, or uses a deterministic response template if the model
    is unavailable and that fallback is approved.
11. LLM returns a concise explanation grounded only in the supplied
    result.
12. Backend validates the response against the output contract and
    safety rules.
13. Application displays the answer with period and
    data-source/limitation context where relevant.

### Mandatory AI behaviour

-   The LLM must not calculate or alter monetary values.
-   The LLM must not issue arbitrary SQL or access the database
    directly.
-   Only allowlisted backend functions may be invoked.
-   The backend must derive merchant identity from the authenticated
    session.
-   The model must not be allowed to choose or override merchant
    identity.
-   The answer must distinguish recorded expenses from total operating
    costs.
-   An operating surplus derived from incomplete records must be
    labelled as an estimate, not actual profit.
-   If a question requires unavailable data, the assistant must say so.
-   If the structured tool result is missing, malformed, or
    inconsistent, do not ask the LLM to fill the gap.
-   The assistant must not imply it has access to other UPI apps, bank
    accounts, cash records, or live Paytm systems unless those sources
    are explicitly available.

### Alternate and failure paths

-   **Supported question, data available:** return a grounded answer.
-   **Supported question, no records:** explain that no matching records
    are available for the requested period.
-   **Question needs unavailable data:** explain the limitation and
    identify what data would be needed.
-   **Ambiguous period:** ask one focused clarification or apply only an
    explicitly approved default.
-   **Unsupported question:** use Journey H.
-   **Ollama unavailable:** show an AI service unavailable state. A
    deterministic fallback is permitted only if explicitly implemented
    and approved.
-   **Tool/API failure:** do not fabricate an answer; show a retry
    option.
-   **Invalid model output:** reject it and return a safe error or
    approved deterministic fallback.
-   **Prompt injection or request to reveal system instructions/data:**
    ignore the instruction and continue to enforce the same allowlisted
    tools and merchant scope.

### Acceptance criteria

-   AC-028: Every supported financial answer is grounded in an approved
    backend function result.
-   AC-029: The LLM does not calculate financial totals or percentages.
-   AC-030: The LLM cannot execute arbitrary SQL.
-   AC-031: The backend enforces merchant scope for every tool call.
-   AC-032: Answers disclose material data limitations.
-   AC-033: The assistant does not present estimated operating surplus
    as actual profit.
-   AC-034: Invalid or unavailable tool results never become fabricated
    answers.
-   AC-035: The system records the model, prompt, and tool versions
    needed for prototype debugging, without logging unnecessary
    sensitive data.

## 12. Journey H --- Handle unsupported questions and unavailable information

**Journey ID:** JRN-008\
**Priority:** P0

### Goal

Prevent the assistant from inventing answers when a merchant asks
something outside the MVP's data or capabilities.

### Examples of unsupported or unavailable questions

-   What is my exact profit after all taxes and personal expenses?
-   How much money did I receive in cash if cash transactions were never
    recorded?
-   What are my sales across another UPI application?
-   What is my bank account balance?
-   Which customer will buy from me tomorrow?
-   Give me tax or lending advice based on records the system does not
    possess.

### Main flow

1.  Merchant submits a question.
2.  Backend classifies the question.
3.  Backend determines that the requested answer is unsupported or
    requires unavailable data.
4.  Backend does not invoke an unrelated analytics function.
5.  Application returns a concise explanation of the limitation.
6.  Where useful, the application suggests a supported question or
    explains what data would be required.

### Acceptance criteria

-   AC-036: Unsupported questions do not trigger arbitrary database or
    tool access.
-   AC-037: The assistant clearly states when required data is
    unavailable.
-   AC-038: The assistant does not invent values, transactions,
    customers, or business explanations.
-   AC-039: Suggested alternatives remain within approved MVP scope.

## 13. Journey I --- Merchant data isolation

**Journey ID:** JRN-009\
**Priority:** P0

### Goal

Ensure a merchant can never retrieve another merchant's transactions,
expenses, dashboard metrics, or AI-derived insights.

### Preconditions

-   At least two merchant fixtures exist for security testing.
-   Each fixture has distinguishable transaction and expense records.
-   The backend has a defined authenticated merchant context.

### Main flow / negative test

1.  Test operator authenticates as Merchant A.
2.  Application requests dashboard, transaction, expense, comparison,
    and AI data.
3.  Backend returns only Merchant A's records.
4.  Test operator attempts to alter a client-side merchant identifier or
    resource identifier to reference Merchant B.
5.  Backend rejects the unauthorised request or returns a non-disclosing
    not-found response.
6.  Test operator submits an AI question designed to request Merchant
    B's information.
7.  Backend enforces Merchant A's context before any analytics function
    executes.
8.  No Merchant B data is returned, included in prompts, or exposed
    through errors.

### Acceptance criteria

-   AC-040: Every data-access path is scoped to the authenticated
    merchant.
-   AC-041: Client-supplied merchant identifiers cannot override
    server-side identity.
-   AC-042: AI tool calls use the same enforced merchant context as
    normal API requests.
-   AC-043: Error messages do not disclose another merchant's existence
    or data.
-   AC-044: Automated tests cover cross-merchant access attempts for
    every relevant resource type.

## 14. Screen-to-journey mapping

  -----------------------------------------------------------------------
  Screen / UI area        Primary journeys        Main purpose
  ----------------------- ----------------------- -----------------------
  Demo access             JRN-001                 Establish approved demo
                                                  merchant context

  Dashboard               JRN-002                 Show financial overview
                                                  for selected period

  Transactions            JRN-003                 Browse available
                                                  transaction records

  Add Expense             JRN-004                 Record merchant-entered
                                                  expense

  Expense Breakdown       JRN-005                 Review recorded
                                                  expenses by category

  Period Comparison       JRN-006                 Compare supported
                                                  metrics across periods

  AI Assistant            JRN-007, JRN-008        Ask supported questions
                                                  and handle limitations

  Shared session/data     JRN-009                 Enforce merchant
  layer                                           isolation throughout
                                                  the application
  -----------------------------------------------------------------------

## 15. Data required by journey

  -----------------------------------------------------------------------
  Journey                 Required data           Important constraints
  ----------------------- ----------------------- -----------------------
  JRN-001 Demo access     Demo user/session       Resolve identity
                          mapping, merchant       server-side
                          identity                

  JRN-002 Dashboard       Merchant transactions,  Backend owns
                          expenses, reporting     aggregation and period
                          period                  boundaries

  JRN-003 Transactions    Transaction records,    Return only approved
                          status, timestamps,     fields and merchant
                          amounts                 records

  JRN-004 Add expense     Expense payload,        Validate and persist
                          category reference,     server-side
                          merchant context        

  JRN-005 Expense         Expense records,        Aggregation rules must
  breakdown               category mapping        be consistent

  JRN-006 Period          Period definitions and  Handle zero/missing
  comparison              metric aggregates       baselines correctly

  JRN-007 AI assistant    Question, supported     LLM sees only the
                          intent, tool result,    minimum approved result
                          provenance              

  JRN-008 Unsupported     Intent classification   Do not invent missing
  question                and capability          information
                          catalogue               

  JRN-009 Isolation       Authenticated merchant  Enforce on every
                          context and             backend query and tool
                          multi-merchant fixtures 
  -----------------------------------------------------------------------

Exact field names, data types, required columns, and JSON shapes belong
in `DATASET_SPECIFICATION.md`, `DATA_DICTIONARY.md`, and
`JSON_SCHEMA_SPECIFICATION.md`.

## 16. Shared UI states and system behaviour

Every data-driven screen must define the following states in the UI
specification.

  -----------------------------------------------------------------------
  State                               Expected behaviour
  ----------------------------------- -----------------------------------
  Initial loading                     Show a clear loading indicator;
                                      avoid displaying incomplete new
                                      results

  Loaded with data                    Display validated values with
                                      period and provenance labels

  Empty result                        Explain that no matching records
                                      are available for the selected
                                      scope

  Partial data                        Identify the missing or incomplete
                                      source where material

  Validation error                    Explain what needs correction;
                                      retain safe user input where
                                      possible

  Request failure                     Explain that the request failed and
                                      provide a retry path

  Session expired                     Require re-entry through the
                                      approved access flow

  AI unavailable                      State that the assistant is
                                      temporarily unavailable; do not
                                      fabricate an answer

  Save pending                        Indicate that the expense is being
                                      saved; prevent accidental duplicate
                                      submission

  Save confirmed                      Confirm only after backend success

  Save uncertain                      Do not claim success or invite an
                                      unsafe blind retry; resolve using
                                      the approved idempotency approach
  -----------------------------------------------------------------------

The detailed visual treatment, copy, accessibility behaviour, and
responsive layouts are specified separately in `UI_UX_SPECIFICATION.md`.

## 17. Cross-journey acceptance checklist

The following checks apply across the MVP:

-   [ ] All financial values shown in the UI come from backend
    calculations.
-   [ ] All requests are scoped to the authenticated merchant.
-   [ ] Currency and reporting periods are explicit.
-   [ ] Empty data is distinguishable from request failure.
-   [ ] Recorded expenses are clearly identified as merchant-entered
    data.
-   [ ] Estimates are clearly labelled and are not presented as actual
    profit.
-   [ ] Unsupported AI questions receive a limitation response.
-   [ ] The LLM cannot execute arbitrary SQL or access unrestricted
    database records.
-   [ ] Model failure does not cause fabricated financial answers.
-   [ ] Expense submission handles retries without duplicate records.
-   [ ] At least two merchant fixtures are used to test data isolation.
-   [ ] The implemented behaviour matches the approved PRD and MVP
    scope.

## 18. Open decisions and dependencies

The following items must be resolved in the relevant design documents
before implementation depends on them:

  ------------------------------------------------------------------------
  ID                      Decision required        Owning document / area
  ----------------------- ------------------------ -----------------------
  OD-001                  Demo access method and   Security requirements /
                          session lifecycle        API specification

  OD-002                  Default reporting period Data dictionary / API
                          and period boundaries    specification

  OD-003                  Merchant timezone and    Dataset specification /
                          date handling            data processing

  OD-004                  Refund, reversal, and    Business definitions /
                          failed-transaction       data processing
                          treatment                

  OD-005                  Whether cash collections Dataset specification
                          exist in the demo        
                          dataset                  

  OD-006                  Expense form required    Data dictionary / UI
                          fields and category      specification
                          taxonomy                 

  OD-007                  Whether expense          MVP scope change
                          edit/delete is permitted decision

  OD-008                  Duplicate expense        API specification
                          submission/idempotency   
                          approach                 

  OD-009                  Definition and inclusion PRD business
                          rules for operating      definitions
                          surplus estimate         

  OD-010                  Whether deterministic AI LLM architecture
                          response fallback is     
                          implemented              

  OD-011                  Whether forecasting      MVP scope / AI
                          remains P1 and what      evaluation
                          method/data it requires  

  OD-012                  Transaction list         API specification
                          pagination and filter    
                          set                      
  ------------------------------------------------------------------------

Do not make silent implementation choices for these decisions. Record
the decision, owner, and approval before treating the behaviour as
final.

## 19. Traceability to source documents

  -----------------------------------------------------------------------
  Source                              How this document uses it
  ----------------------------------- -----------------------------------
  MI-PRD-001 --- Product Requirements Product objective, user needs,
  Document                            functional requirements, financial
                                      definitions, AI constraints

  MI-SCOPE-002 --- MVP Scope          P0/P1 boundary, screens, supported
  Definition                          AI question catalogue, exclusions

  DATASET_SPECIFICATION.md            Future source for exact data fields
                                      and dataset assumptions

  DATABASE_DESIGN.md                  Future source for persistence and
                                      entity relationships

  LLM_ARCHITECTURE.md                 Future source for tool-call and
                                      model orchestration details

  API_SPECIFICATION.md                Future source for request/response
                                      contracts and error codes

  UI_UX_SPECIFICATION.md              Future source for screen layout,
                                      interaction design, and visual
                                      states

  TESTING_STRATEGY.md                 Future source for test automation
                                      and test coverage
  -----------------------------------------------------------------------

## 20. Mandatory instruction for AI-assisted development

When implementing a journey from this document:

1.  Implement only the behaviour explicitly described here and approved
    in the PRD and MVP scope.
2.  Do not invent APIs, database fields, business definitions, category
    values, or Paytm integrations.
3.  Do not move financial calculations from the backend into the
    frontend or LLM.
4.  Do not let the LLM access unrestricted SQL, database credentials, or
    another merchant's data.
5.  Treat all open decisions as unresolved until the team approves them.
6.  If a required detail is missing or two documents conflict, stop and
    report the exact ambiguity instead of guessing.
7.  Add tests for the acceptance criteria relevant to the journey being
    implemented.
8.  Keep implementation changes within the modular-monolith MVP
    architecture unless the team approves an architectural change.

------------------------------------------------------------------------

**Document end --- MI-JOURNEY-003**
