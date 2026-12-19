# UI/UX Specification

**Document ID:** MI-UI-015\
**Version:** 0.1\
**Status:** Draft for team review\
**Product:** Paytm Merchant Intelligence\
**Date:** 19 December 2026\
**Precedence:** This document defines proposed UI/UX behaviour for the
hackathon MVP. It does not claim to reproduce Paytm's production design
system or brand guidelines.

------------------------------------------------------------------------

## 1. Purpose

Define the screens, navigation, interaction patterns, visualisation
rules, accessibility expectations, and frontend integration boundaries
for the Merchant Intelligence MVP.

The interface should help a small merchant understand recorded business
activity without requiring accounting knowledge. It must make the source
and limitations of every important number clear.

## 2. Scope and dependencies

### In scope

-   Demo access or sign-in flow appropriate to the implemented
    authentication mode.
-   Dashboard and reporting-period selection.
-   Transaction list and transaction details where supported.
-   Expense history and manual expense entry.
-   Expense category breakdown.
-   Period comparison.
-   AI assistant for supported, backend-defined analytics questions.
-   Loading, empty, validation, error, and dependency-unavailable
    states.
-   Responsive desktop, tablet, and mobile layouts.

### Dependencies

This specification depends on the PRD, MVP scope, user journeys, dataset
specification, data dictionary, database design, processing pipeline,
LLM architecture, prompt specification, AI tool definitions, evaluation
specification, JSON schema specification, API specification, and system
architecture.

If those documents contain an unresolved decision, the frontend must not
silently invent a business rule. Record the decision and use a clearly
labelled temporary implementation only after team approval.

### Out of scope

-   Reproducing Paytm's proprietary production interface.
-   Unapproved Paytm logos, brand assets, or exact brand colours.
-   Production authentication or live Paytm integration unless
    separately implemented and authorised.
-   Accounting, tax, inventory, payroll, lending, or bank-management
    interfaces.
-   Claims based on cash or external payment channels not represented in
    the approved data.

## 3. UX goals and principles

1.  **Merchant-first:** Use familiar language and prioritise the
    questions a merchant needs answered.
2.  **Low cognitive load:** Present the most important information
    first; avoid dense dashboards and unnecessary charts.
3.  **Explain every number:** Label the reporting period, currency,
    source, and whether a value is observed, manually entered, or
    estimated.
4.  **Do not overstate certainty:** Never label a simple
    collections-minus-expenses calculation as actual profit.
5.  **Consistent definitions:** A metric must use the same approved
    backend definition on every screen.
6.  **Useful failure states:** Explain what failed and what the merchant
    can do next. Do not replace errors with zero values.
7.  **Responsive by default:** Core journeys must work on narrow screens
    as well as desktop.
8.  **Accessible interaction:** Support keyboard navigation, visible
    focus, readable contrast, and semantic controls.
9.  **Progressive disclosure:** Show a concise summary first and details
    when the merchant asks for them.
10. **Honest AI:** Make it clear that AI explanations are based on
    available recorded data and approved analytics.

## 4. Persona assumptions

The MVP may use an illustrative merchant persona (for example, "Rajesh")
to make flows concrete. This is a design aid, not evidence from customer
research.

Assumptions to validate: - The merchant may not understand accounting
terminology. - The merchant wants quick answers about collections,
refunds, and recorded expenses. - The merchant may use a mobile device
as the primary interface. - The merchant needs to distinguish payment
records from expenses entered manually.

Do not treat these assumptions as confirmed user research findings.

## 5. Information architecture and navigation

Proposed primary navigation:

-   **Overview** --- dashboard and selected-period summary.
-   **Transactions** --- recorded payment activity.
-   **Expenses** --- manually recorded expenses and expense history.
-   **Insights** --- category breakdown and period comparison.
-   **AI Assistant** --- natural-language questions about supported
    data.

Navigation may be a sidebar on desktop and a compact menu or bottom
navigation on mobile. Use the same labels and destinations across
breakpoints.

The selected reporting period should be visible on relevant screens.
Changing the period on one screen must not silently change another
screen unless shared global filter behaviour is deliberately implemented
and documented.

## 6. Screen inventory

  -----------------------------------------------------------------------
  Screen                  Purpose                 Priority
  ----------------------- ----------------------- -----------------------
  Demo access / sign-in   Establish the demo      P0
                          merchant context        

  Overview dashboard      Summarise recorded      P0
                          activity                

  Transactions            Inspect payment records P0

  Transaction details     Inspect one record      P0, if supported by API
                          where useful            

  Expenses                View manually entered   P0
                          expenses                

  Add expense             Record an expense       P0

  Expense breakdown       Understand recorded     P0
                          expenses by category    

  Period comparison       Compare two supported   P0
                          periods                 

  AI assistant            Ask supported questions P0
  -----------------------------------------------------------------------

## 7. Screen specifications

### 7.1 Demo access / sign-in

**Purpose:** Establish a controlled demo session and merchant context.

**Elements:** - Product name as approved by the team. - Clear demo or
sign-in explanation. - Only the access controls supported by the
implemented authentication design. - Error feedback for invalid or
unavailable access.

**Rules:** - Do not present a mock login as production-grade
authentication. - Do not allow the user to choose an arbitrary merchant
ID if that could bypass server-side identity enforcement. - If the
hackathon build uses a fixed demo merchant, label the environment as a
demo.

**States:** Initial, submitting, access denied, service unavailable,
authenticated.

### 7.2 Overview dashboard

**Purpose:** Give the merchant a quick, accurate view of activity in the
selected period.

**Proposed hierarchy:** 1. Page title and reporting-period selector. 2.
Summary metrics supported by the backend, such as successful
collections, refunds, and recorded expenses. 3. Clear source/provenance
labels. 4. A trend or comparison only when sufficient valid data exists.
5. Shortcuts to transactions, expenses, and the AI assistant.

**Metric presentation:** - Use the backend's approved definitions and
values. - Display currency and period near the metric. - Distinguish
payment transaction data from manually entered expenses. - Do not imply
that the dashboard captures all business income or costs. - Do not
display a metric called "profit" unless a separate, approved accounting
definition and complete supporting data exist. - If showing collections
less recorded expenses, label it descriptively (for example,
"Collections minus recorded expenses") and explain that it is not actual
profit.

**Interactions:** - Change reporting period using approved period
options. - Navigate to a filtered transaction or expense view where
supported. - Open the assistant with a suggested question, without
fabricating an answer.

**States:** - Loading: use restrained skeletons or progress
indication. - Empty: explain that no records are available for the
selected period. - Partial: identify which data source or metric is
unavailable. - Error: show a retry action when retry is safe. - Success:
show values with period and provenance.

### 7.3 Transactions list

**Purpose:** Let the merchant inspect payment records represented in the
dataset.

**Proposed fields:** - Transaction date/time, formatted in the approved
timezone. - Description or counterparty label, if available and safe to
display. - Amount and currency. - Status. - Provenance/source label
where useful.

**Interactions:** - Filter by supported period and status. - Sort only
by fields supported by the API. - Paginate or load more using the API
contract. - Open transaction details only if the endpoint and required
fields are implemented.

**Rules:** - Do not infer missing descriptions, customer identity, or
payment channel. - Do not treat pending, failed, refunded, or reversed
records as successful collections. - Follow the approved amount-sign and
refund/reversal conventions. - Avoid exposing unnecessary personal or
sensitive transaction information.

**States:** Loading, no transactions, no filter matches, API error, and
populated list.

### 7.4 Transaction details

**Purpose:** Show the approved details of one transaction.

Display only fields returned by the backend and approved for the demo.
Include status, amount, timestamp, and source where available. Do not
invent a customer profile, settlement state, or refund relationship.

If a detail endpoint is not implemented, omit the detail screen rather
than creating a misleading mock record.

### 7.5 Expenses list

**Purpose:** Show expenses entered into the MVP.

**Elements:** - Reporting-period selector or date filter. - Expense
date, category, description, and amount. - Total recorded expenses for
the selected period, if returned by the backend. - Add-expense action.

**Rules:** - Label these as recorded or manually entered expenses. - Do
not imply that the list contains every cost incurred by the business. -
Distinguish no records from an unavailable service.

### 7.6 Add expense

**Purpose:** Allow the merchant to record an expense.

**Proposed fields:** - Amount. - Category selected from the approved
category list. - Expense date/time. - Description, optional unless the
final API contract requires it.

**Interaction and validation:** - Validate required fields before
submission. - Validate amount using the agreed currency precision and
positive-value rule. - Do not use binary floating-point arithmetic to
calculate or transform money. - Prevent accidental duplicate submissions
while a request is in progress. - Show a clear success confirmation only
after the backend confirms creation. - On failure, preserve entered
values where safe and explain the error. - Do not optimistically show a
saved expense before server confirmation.

The exact field names, maximum lengths, category rules, timezone
handling, and idempotency behaviour must follow the approved API and
JSON contracts.

### 7.7 Expense category breakdown

**Purpose:** Explain how recorded expenses are distributed across
categories.

**Elements:** - Selected reporting period. - Total recorded expenses. -
Category labels and values. - A chart only when the data is suitable and
legible. - A tabular or textual alternative to the chart.

**Rules:** - Use backend-calculated category totals and percentages. -
Do not calculate authoritative financial aggregates in the browser. -
Make the chart's currency, period, and source clear. - Handle
uncategorised or unavailable categories according to the backend
response; do not silently discard them. - If there are no expense
records, show an empty state rather than a misleading zero-sized chart.

### 7.8 Period comparison

**Purpose:** Compare two periods using consistent metric definitions.

**Elements:** - Clearly labelled current and comparison periods. -
Metrics available for both periods. - Absolute and percentage change
only when returned or defined by the backend. - Explanation when a
percentage change is undefined, such as a zero baseline.

**Rules:** - Do not compare different period lengths without making that
difference explicit. - Do not invent a percentage when the baseline is
zero or unavailable. - Distinguish "no records" from "data
unavailable". - Use the same metric definition and source for both
periods.

### 7.9 AI assistant

**Purpose:** Let the merchant ask natural-language questions about
supported analytics.

**Suggested question examples:** - "How much did I collect this week?" -
"Show my recorded expenses this month." - "Which expense category was
highest?" - "Compare this month with last month."

Only show suggestions that map to implemented and evaluated backend
tools.

**Answer layout:** - Direct answer in plain language. - Period
covered. - Metric/source context. - Supporting breakdown or values when
returned by the backend. - A short limitation statement when the
available data is incomplete or does not represent all business
activity.

**Interaction states:** - Idle with suggested questions. - User message
submitted. - Waiting for backend/LLM response. - Clarification
required. - Answer returned. - Unsupported request. - Validation or
service error. - LLM unavailable while non-AI features remain usable.

**Rules:** - The frontend sends the user's message to the application
API; it does not call Ollama directly. - The backend owns identity, tool
selection/execution, financial calculations, and response validation. -
Render only the structured response contract. Treat model-generated text
as untrusted display content and render it safely. - Do not render
arbitrary tool calls, raw SQL, hidden prompts, stack traces, or internal
credentials. - Do not imply that the assistant can see cash, other UPI
apps, bank accounts, or unrecorded costs. - Do not display fabricated
typing indicators or streaming behaviour unless actually implemented. -
Make estimates visibly distinct from observed values. - Provide a clear
path to correct the question or choose a supported suggestion.

## 8. Provenance and financial language

The UI must distinguish these data classes wherever they materially
affect interpretation:

  -----------------------------------------------------------------------
  Data class              Suggested label         Meaning
  ----------------------- ----------------------- -----------------------
  Payment transaction     Recorded payment data   Present in the approved
  records                                         transaction dataset

  Merchant-entered        Manually recorded       Entered by the merchant
  expenses                expense                 in the application

  Derived analytics       Calculated from         Deterministically
                          recorded data           computed by backend
                                                  logic

  Forecast or estimate    Estimate                Modelled or projected,
                                                  not an observed fact

  Missing or unavailable  Not available           Cannot be determined
  data                                            from the current data
  -----------------------------------------------------------------------

Labels are proposed wording and should be tested for merchant
comprehension.

Never use "actual profit" for collections less recorded expenses. Avoid
statements such as "your business earned" if the data only represents
one payment source or an incomplete set of costs.

## 9. Design system foundations

The following are implementation proposals, not official Paytm design
rules.

### Typography

-   Use a readable, consistent type scale.
-   Make page titles, metric values, labels, and supporting explanations
    visually distinct.
-   Avoid tiny text for currency, dates, status, and provenance.

### Spacing and layout

-   Use a consistent spacing scale.
-   Group related information and avoid overly dense cards.
-   Keep primary actions visually clear without making every element
    prominent.

### Semantic colour

Define semantic tokens for: - Primary action. - Success. - Warning. -
Error. - Neutral/informational. - Text and surfaces.

Do not rely on colour alone to communicate status. Pair colour with text
or an icon and accessible labels.

### Components

Create reusable components for: - Application shell and navigation. -
Page header and period selector. - Metric card. - Provenance label. -
Status badge. - Data table/list. - Empty, loading, and error states. -
Form field and validation message. - Chart container and chart
fallback. - Assistant message and clarification prompt.

## 10. UI state matrix

  -----------------------------------------------------------------------
  State                               Expected behaviour
  ----------------------------------- -----------------------------------
  Initial                             Show page structure and available
                                      actions

  Loading                             Indicate progress; prevent
                                      duplicate writes

  Success                             Render validated API data

  Empty                               Explain that no records exist for
                                      the selected scope

  No filter matches                   Explain that records exist outside
                                      the selected filter, if known

  Validation error                    Identify the field and corrective
                                      action

  API error                           Show a safe message and retry where
                                      appropriate

  Dependency unavailable              Keep unrelated features usable;
                                      identify the unavailable capability

  Partial data                        Display available metrics and
                                      explicitly identify missing data

  Unauthorized                        Clear session or show access
                                      guidance; never fall back to
                                      another merchant

  Not found                           Explain that the requested record
                                      is unavailable
  -----------------------------------------------------------------------

Do not render `0` as a substitute for null, missing, unavailable, or
failed data.

## 11. Responsive behaviour

### Mobile

-   Prioritise the dashboard summary and primary navigation.
-   Convert wide tables into readable stacked rows or allow deliberate
    horizontal scrolling.
-   Keep forms single-column.
-   Ensure touch targets are comfortably usable.
-   Keep period and provenance labels visible.

### Tablet

-   Use a compact navigation layout.
-   Use two-column cards only when content remains readable.
-   Avoid compressing tables until important values become ambiguous.

### Desktop

-   Use a stable navigation region and content area.
-   Use available width for tables and comparison layouts without
    excessive whitespace.
-   Keep key filters and page context visible.

Responsive behaviour must be tested at representative narrow, medium,
and wide viewport sizes. Exact breakpoints are an implementation
decision.

## 12. Frontend architecture and component boundaries

Proposed organisation:

``` text
frontend/
  src/
    app/
      routes/
      providers/
    components/
      layout/
      feedback/
      data-display/
      forms/
      charts/
    features/
      dashboard/
      transactions/
      expenses/
      analytics/
      assistant/
    services/
      api-client.ts
    types/
    utils/
    styles/
```

Guidelines: - Organise UI and state by feature. - Keep API calls in a
shared client or feature service, not scattered through presentational
components. - Keep reusable visual components free of business-specific
data fetching. - Use typed request and response models aligned with the
JSON/API specifications. - Keep authentication/session handling
centralised. - Avoid a global state library unless actual cross-feature
complexity justifies it.

## 13. API integration and financial calculation boundary

The frontend consumes the application-owned API described in
`MI-API-013`.

Rules: - Do not call Paytm production APIs directly from the browser. -
Do not call Ollama directly from the browser. - Do not calculate
authoritative collections, refunds, expenses, comparison totals, or
percentages in the UI. - Do not use JavaScript floating-point arithmetic
for financial calculations. - Format backend-provided money values for
display without changing their meaning. - Validate response shapes and
handle API errors explicitly. - Never accept merchant identity from an
editable client field as proof of authorisation. - Keep secrets and
internal service credentials out of frontend code.

Any client-side calculation should be limited to non-authoritative
presentation behaviour and must not change financial values.

## 14. Charts and visualisation rules

-   Use charts only when they make a supported comparison or
    distribution easier to understand.
-   Always provide a readable textual or tabular equivalent.
-   Label axes, categories, period, and currency.
-   Avoid 3D charts and decorative visualisations that distort
    comparisons.
-   Do not show a trend line when the underlying dates or records are
    incomplete without explaining the limitation.
-   Do not infer missing days as zero unless the backend explicitly
    defines that treatment.
-   Ensure charts resize correctly and remain understandable on mobile.
-   Use backend-provided aggregates and ordering.

## 15. Accessibility requirements

Target WCAG 2.2 AA as an implementation goal, subject to team testing.

Minimum expectations: - Semantic headings, landmarks, buttons, labels,
and form controls. - Keyboard access to navigation, filters, dialogs,
and forms. - Visible focus indicators. - Sufficient text and control
contrast. - Accessible names for icon-only controls. - Error messages
associated with the relevant fields. - Status changes announced
appropriately to assistive technology. - Do not rely on colour alone. -
Respect reduced-motion preferences. - Charts have textual summaries or
data tables.

## 16. Usability testing plan

Conduct short task-based tests with representative reviewers. The
illustrative persona is not a substitute for actual participants.

Suggested tasks: 1. Find collections for a selected period. 2. Find a
transaction with a specified status. 3. Add a manually recorded expense.
4. Find the largest expense category. 5. Compare two reporting periods.
6. Ask the assistant a supported question. 7. Identify whether a
displayed number is transaction data, manually entered, calculated, or
estimated. 8. Identify what the dashboard does not include.

Observe completion, errors, confusion, and whether users misinterpret
collections-minus-expenses as profit. Record findings and prioritise
changes by severity.

## 17. Acceptance criteria

-   Every financial metric shows or clearly inherits its reporting
    period.
-   The source/provenance of payment and expense data is understandable.
-   No UI labels collections less recorded expenses as actual profit.
-   Empty, unavailable, partial, and error states are distinguishable.
-   Expense creation shows success only after backend confirmation.
-   Filters and period comparisons use the API's approved definitions.
-   The assistant only displays the structured response returned by the
    application backend.
-   The UI does not imply access to data sources that are not
    integrated.
-   Core non-AI journeys continue to work when Ollama or the LLM service
    is unavailable.
-   Core journeys are usable at mobile, tablet, and desktop widths.
-   Keyboard navigation and visible focus are verified.
-   No frontend route or request can select another merchant's data by
    changing a client-supplied identifier.

## 18. Open decisions

The team must confirm: - Authentication/demo access mechanism. - Final
screen inventory and whether transaction detail is required. - Reporting
periods and timezone display. - Currency and number-formatting locale. -
Final category list and category-editing policy. - Exact metric names
and approved definitions. - Whether assistant conversation history is
included. - Whether charts use a particular charting library. - Exact
responsive breakpoints. - Whether any Paytm visual assets or brand
guidance are authorised for use. - Accessibility testing approach and
supported browsers.

Do not silently resolve these decisions in code.

## 19. Definition of done

The UI/UX implementation is complete when: - P0 screens and journeys are
implemented against approved API contracts. - Each screen has loading,
empty, error, and relevant partial-data states. - Financial terminology
and provenance are reviewed. - Responsive behaviour is verified. -
Accessibility checks are completed. - No frontend financial business
logic duplicates backend calculations. - AI assistant failure does not
break non-AI features. - Acceptance criteria and relevant user journeys
pass. - Open decisions affecting correctness are resolved or explicitly
documented.

## 20. Mandatory instructions for AI coding tools

When implementing this specification:

1.  Read the relevant product, data, API, JSON, and architecture
    documents before coding.
2.  Treat approved contracts as the source of truth. Do not invent
    fields, endpoints, categories, statuses, or business rules.
3.  Do not invent Paytm brand guidelines, logos, colours, or production
    integrations.
4.  Do not move financial calculations from the backend into the
    frontend.
5.  Do not call Ollama or external payment services directly from
    browser code.
6.  Do not weaken merchant isolation or authentication to make the demo
    easier.
7.  Do not label incomplete financial measures as profit.
8.  Do not replace missing or failed data with zero.
9.  Implement all relevant UI states, not only the happy path.
10. Keep changes within the existing architecture and explain any
    proposed architectural change before applying it.
11. Add or update tests for interactions, validation, API states,
    responsiveness, and access boundaries.
12. If a requirement is ambiguous or conflicts with another document,
    stop and report the exact conflict instead of guessing.

------------------------------------------------------------------------

**End of Document MI-UI-015**
