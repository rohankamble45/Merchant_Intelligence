# Merchant Intelligence --- Dataset Specification

  -----------------------------------------------------------------------
  Field                               Value
  ----------------------------------- -----------------------------------
  Document ID                         MI-DATA-004

  Version                             0.1

  Status                              Draft for team review

  Product                             Paytm Merchant Intelligence

  Team                                Finvision

  Team members                        Rohan K, Sheetal Pawar

  Date                                19 December 2026

  Depends on                          MI-PRD-001 --- Product Requirements
                                      Document; MI-SCOPE-002 --- MVP
                                      Scope Definition; MI-JOURNEY-003
                                      --- User Journeys
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 1. Purpose

This document defines the dataset required to build and demonstrate the
Merchant Intelligence MVP. It specifies the logical datasets, field
requirements, data provenance, validation rules, synthetic-data
expectations, and minimum test fixtures.

It is a dataset contract, not a database schema. Physical table names,
indexes, constraints, and relationships will be defined in
`DATABASE_DESIGN.md`. Exact API request and response shapes will be
defined in `JSON_SCHEMA_SPECIFICATION.md`.

The dataset must support the approved P0 journeys:

-   Merchant dashboard and reporting-period filters.
-   Transaction browsing.
-   Manual expense entry and expense history.
-   Expense category breakdown.
-   Period comparison.
-   AI answers grounded in approved backend analytics functions.
-   Merchant data-isolation testing.

## 2. Governing principles

1.  **No invented source data:** every record must be synthetic,
    manually entered through the application, or obtained from an
    authorised source.
2.  **Preserve provenance:** a transaction imported from a supplied
    dataset must remain distinguishable from an expense entered by the
    merchant.
3.  **Do not infer unavailable activity:** payment transactions do not
    reveal cash activity unless cash records are explicitly supplied.
4.  **Separate facts from estimates:** observed payment records,
    merchant-entered expenses, and derived estimates must have distinct
    definitions.
5.  **Backend owns financial calculations:** totals, aggregations,
    comparisons, and derived metrics are calculated in backend code
    using decimal-safe arithmetic.
6.  **Merchant isolation:** every business record must be associated
    with a merchant and every query must be scoped to the authenticated
    merchant.
7.  **Reproducibility:** synthetic fixtures must be deterministic and
    version-controlled so the team can reproduce demo results.
8.  **Minimise personal data:** do not include real customer names,
    phone numbers, UPI IDs, bank account details, or other unnecessary
    personal information.

## 3. Dataset scope

### 3.1 Required logical datasets

  ------------------------------------------------------------------------
  Dataset           Priority          Purpose            Origin
  ----------------- ----------------- ------------------ -----------------
  Merchants         P0                Identify the demo  Synthetic fixture
                                      merchant and       
                                      enforce data       
                                      ownership          

  Transactions      P0                Support            Synthetic or
                                      collections        authorised
                                      summary,           anonymised input
                                      transaction list,  
                                      and period         
                                      comparisons        

  Expense           P0                Provide controlled Approved
  categories                          categories for     application
                                      manual expense     reference data
                                      entry and          
                                      aggregation        

  Expenses          P0                Store              Application input
                                      merchant-entered   / synthetic
                                      business expenses  fixture

  Data provenance   P0                Identify source,   Dataset metadata
  metadata                            record type, and   and application
                                      relevant           
                                      limitations        

  Forecast-ready    P1                Potential input    Derived only if
  historical                          for a basic        forecasting is
  aggregates                          historical         approved
                                      forecast           
  ------------------------------------------------------------------------

### 3.2 Explicitly excluded data

The MVP must not assume availability of:

-   Live Paytm production transaction feeds or APIs.
-   Transactions from other UPI applications.
-   Bank account balances or bank statements.
-   Unrecorded cash collections or cash expenses.
-   Inventory, supplier invoices, payroll, tax liabilities, or personal
    expenses.
-   Customer identity or repeat-customer history unless a lawful,
    approved, privacy-safe identifier is included in a supplied dataset.

Do not create fake integrations or label synthetic records as live Paytm
data.

## 4. Dataset relationship overview

The logical relationship is:

``` text
Merchant
  |-- Transactions
  |
  |-- Expenses
          |
          +-- Expense Category

Dataset / Import Metadata
  |-- identifies the origin and version of supplied records
```

Every transaction and expense belongs to one merchant. An expense
references one approved category. Imported records should retain enough
metadata to trace the source file or fixture version.

This is a conceptual relationship model. The exact relational design is
specified in `DATABASE_DESIGN.md`.

## 5. Merchant dataset

### 5.1 Purpose

Represents the business context used to scope all merchant data.

### 5.2 Required logical fields

  ------------------------------------------------------------------------
  Field            Type (logical)                Required Description /
                                                          rule
  ---------------- ---------------- --------------------- ----------------
  merchant_id      String / UUID                      Yes Stable unique
                                                          identifier;
                                                          generated for
                                                          synthetic
                                                          fixtures

  display_name     String                             Yes Demo display
                                                          name; may be
                                                          fictional

  business_type    String                             Yes Broad business
                                                          category used in
                                                          the demo

  currency_code    String                             Yes ISO-style
                                                          currency code;
                                                          MVP default
                                                          proposed as INR

  timezone         String                             TBD Required before
                                                          date-boundary
                                                          logic is
                                                          finalised

  created_at       Timestamp                          Yes Record creation
                                                          timestamp
  ------------------------------------------------------------------------

### 5.3 Fixture requirements

-   Include at least two merchants for isolation tests.
-   Use fictional business names and non-identifying fixture values.
-   Give the merchants distinguishable transaction and expense records
    so accidental cross-merchant access can be detected.
-   The demo UI may expose only one primary merchant, but backend tests
    must include the second merchant.

## 6. Transaction dataset

### 6.1 Purpose

Represents payment transaction records available to the MVP. These
records support transaction browsing and payment-collection analytics.

A transaction record is not automatically equivalent to recognised
accounting revenue or business profit. The product must use the approved
metric definitions from the PRD.

### 6.2 Required logical fields

  --------------------------------------------------------------------------------------
  Field                     Type (logical)                Required Description / rule
  ------------------------- ---------------- --------------------- ---------------------
  transaction_id            String                             Yes Unique internal
                                                                   record identifier

  merchant_id               String / UUID                      Yes Owner of the
                                                                   transaction

  source_transaction_id     String                     Conditional Original source
                                                                   identifier, if
                                                                   provided and safe to
                                                                   retain

  transaction_timestamp     Timestamp                          Yes Time the transaction
                                                                   occurred; timezone
                                                                   interpretation must
                                                                   be documented

  amount                    Decimal                            Yes Monetary amount;
                                                                   never use binary
                                                                   floating-point for
                                                                   persisted money

  currency_code             String                             Yes Currency for the
                                                                   amount

  transaction_status        Enum / String                      Yes Must use an approved
                                                                   status mapping

  transaction_type          Enum / String                      Yes Must use an approved
                                                                   type mapping, if
                                                                   source supplies it

  payment_method            String / Enum              Conditional Only when present in
                                                                   the source data

  source_type               Enum / String                      Yes For example,
                                                                   `synthetic_fixture`
                                                                   or
                                                                   `authorised_import`

  source_record_reference   String                     Conditional Trace to source row
                                                                   or record, without
                                                                   exposing sensitive
                                                                   source content

  created_at                Timestamp                          Yes Ingestion or fixture
                                                                   creation timestamp
  --------------------------------------------------------------------------------------

### 6.3 Transaction status handling

The source dataset may use different status labels. Before importing,
map source values into a controlled internal status set.

Proposed internal statuses for team review:

-   `SUCCESS`
-   `FAILED`
-   `PENDING`
-   `REFUNDED`
-   `REVERSED`
-   `UNKNOWN`

These are proposed canonical values, not an assertion about any Paytm
API contract. The team must approve the mapping and determine whether a
refund or reversal is represented as a separate record, a status change,
or both.

Do not include failed or pending transactions in successful collection
totals unless the approved business definition explicitly requires it.

### 6.4 Transaction type and payment method

Do not assume that the source provides reliable distinctions between
UPI, card, wallet, or cash. Store a payment method only when it is
present in the authorised source or synthetic fixture definition.

Cash entries, if included, must be explicitly represented as recorded
cash transactions and must not be inferred from the absence of digital
payment records.

### 6.5 Transaction validation

-   `transaction_id` must be unique within the application.
-   `merchant_id` must reference a known merchant.
-   `amount` must be a valid decimal monetary value.
-   `currency_code` must match the merchant's configured currency for
    the MVP unless multi-currency support is explicitly approved.
-   `transaction_timestamp` must be parseable and have a documented
    timezone interpretation.
-   `transaction_status` must map to an approved canonical value.
-   Duplicate source records must be detected using an approved
    deduplication key.
-   Invalid records must be rejected or quarantined with a reason; never
    silently alter their values.

## 7. Expense category dataset

### 7.1 Purpose

Provides the controlled list of categories that merchants can select
when recording expenses.

### 7.2 Required logical fields

  -------------------------------------------------------------------------
  Field            Type (logical)                Required Description /
                                                          rule
  ---------------- ---------------- --------------------- -----------------
  category_id      String                             Yes Stable unique
                                                          category
                                                          identifier

  category_name    String                             Yes Merchant-facing
                                                          category label

  is_active        Boolean                            Yes Whether the
                                                          category can be
                                                          selected for new
                                                          expenses

  display_order    Integer                       Optional Stable UI
                                                          ordering
  -------------------------------------------------------------------------

### 7.3 Category taxonomy

The final category taxonomy is an open decision. Do not invent a large
category list or hardcode labels across the application.

The team must approve a small, understandable set suitable for the demo
merchant. The same category identifiers must be used by the UI, backend
validation, expense records, and analytics functions.

If historical imported expenses have categories that do not map to the
approved taxonomy, use an explicitly approved `Uncategorised` mapping or
reject/quarantine the record. Do not silently assign a category based on
a guess.

## 8. Expense dataset

### 8.1 Purpose

Stores expenses entered by the merchant through the application. These
are merchant-recorded expenses and may not represent all costs incurred
by the business.

### 8.2 Required logical fields

  -----------------------------------------------------------------------------
  Field            Type (logical)                Required Description / rule
  ---------------- ---------------- --------------------- ---------------------
  expense_id       String / UUID                      Yes Unique expense
                                                          identifier

  merchant_id      String / UUID                      Yes Owner of the expense

  category_id      String                             Yes Reference to an
                                                          approved expense
                                                          category

  amount           Decimal                            Yes Positive monetary
                                                          amount

  currency_code    String                             Yes Currency for the
                                                          amount

  expense_date     Date or                            Yes Date the expense
                   timestamp                              relates to; exact
                                                          representation
                                                          requires approval

  description      String                     Conditional Optional or required
                                                          based on approved
                                                          form design

  source_type      Enum / String                      Yes For example,
                                                          `merchant_entered` or
                                                          `synthetic_fixture`

  created_at       Timestamp                          Yes Time the record was
                                                          created

  updated_at       Timestamp                     Optional Needed if editing is
                                                          approved
  -----------------------------------------------------------------------------

### 8.3 Expense rules

-   Expenses are entered by the merchant or created as clearly labelled
    synthetic fixtures.
-   Expense amounts must be positive decimal values.
-   Expense category must reference an active approved category at
    creation time, unless an explicit historical-data rule is approved.
-   Expense records must be scoped to the authenticated merchant.
-   A retry of the same submission must not create a duplicate record.
-   Editing and deletion are not assumed to be in MVP scope. Do not
    implement them without approval.
-   Do not assume that the expense list includes every cost incurred by
    the business.

## 9. Provenance and data quality

### 9.1 Required provenance distinctions

At minimum, the application and analytics layer must preserve these
distinctions:

  --------------------------------------------------------------------------
  Provenance label        Meaning                    Example
  ----------------------- -------------------------- -----------------------
  Payment transaction     A transaction record       Successful digital
  data                    supplied by the approved   payment record
                          dataset/source             

  Merchant-entered        Expense manually recorded  Rent or utility expense
  expense                 by the merchant            entered in the form

  Synthetic fixture       Artificial data created    Fictional transaction
                          for                        used in a demo
                          development/demo/testing   

  Derived metric          Value calculated by        Monthly successful
                          deterministic backend      collections total
                          logic from source records  

  Estimate                A derived value that       Operating surplus
                          relies on incomplete or    estimate
                          assumption-based coverage  
  --------------------------------------------------------------------------

### 9.2 Dataset manifest

Each dataset import or synthetic fixture release should have a manifest
containing:

  -----------------------------------------------------------------------
  Manifest field                      Description
  ----------------------------------- -----------------------------------
  dataset_name                        Logical dataset name

  dataset_version                     Version identifier

  source_type                         Synthetic, authorised anonymised
                                      import, or application-entered

  created_at                          Creation or extraction timestamp

  record_count                        Number of records

  currency                            Currency represented

  timezone_assumption                 Timezone used to interpret
                                      timestamps

  schema_version                      Version of the expected input
                                      structure

  notes                               Known limitations, transformations,
                                      and exclusions
  -----------------------------------------------------------------------

Do not include credentials, access tokens, raw personal identifiers, or
secrets in the manifest.

### 9.3 Data quality status

The import process should be able to identify:

-   Valid records.
-   Rejected records.
-   Duplicate records.
-   Records with unmapped statuses or categories.
-   Missing required values.
-   Invalid timestamps or monetary amounts.

The exact quarantine storage and reporting mechanism will be specified
in `DATA_PROCESSING_PIPELINE.md`.

## 10. Reporting and analytics coverage

The dataset must support the following P0 analytics when the required
records are present.

  -----------------------------------------------------------------------
  Metric / output         Required source data    Important limitation
  ----------------------- ----------------------- -----------------------
  Successful collections  Transactions, status    Apply approved
  for a period            mapping, timestamps,    refund/reversal rules
                          amount, currency        

  Transaction count       Transactions and        Define whether count
                          approved inclusion      includes only
                          rules                   successful records

  Transaction list        Transaction records     Only fields available
                                                  in the source may be
                                                  displayed

  Recorded expenses for a Expenses and expense    Does not imply all
  period                  dates                   business costs are
                                                  captured

  Expense category totals Expenses and category   Must reconcile with
                          mapping                 included expense total

  Period comparison       Period aggregates       Handle missing/zero
                                                  baseline correctly

  Operating surplus       Approved collection and Must be labelled
  estimate                expense definitions     estimate; not actual
                                                  profit

  Recorded cash           Explicit cash           Never infer cash
  collections             transaction records, if activity
                          supplied                

  Repeat-customer insight Stable, approved        P1 only; do not infer
                          privacy-safe customer   identity from
                          identifier              unreliable fields

  Historical forecast     Sufficient historical   P1 only; display
                          observations and        uncertainty and
                          approved method         limitations
  -----------------------------------------------------------------------

## 11. Synthetic dataset requirements

### 11.1 Purpose

Synthetic data enables the team to build and demonstrate the MVP without
relying on unconfirmed production integrations or exposing real
merchant/customer data.

### 11.2 Required fixture scenarios

The initial fixture set must include:

1.  **Primary demo merchant:** enough transactions across multiple dates
    to demonstrate daily, weekly, and monthly summaries.
2.  **Second merchant:** distinguishable records for cross-merchant
    isolation tests.
3.  **Successful transactions:** records that contribute to the approved
    collection metric.
4.  **Non-successful transactions:** failed and/or pending records to
    test status handling.
5.  **Refund/reversal scenario:** include only after the team approves
    the representation and calculation rules.
6.  **Multiple expense categories:** enough expense records to
    demonstrate a category breakdown.
7.  **Expense-free period:** a period with no recorded expenses to test
    empty states.
8.  **Transaction-free period:** a period with no matching transactions
    to test empty states.
9.  **Boundary timestamps:** records near reporting-period boundaries to
    test timezone and date handling after those rules are approved.
10. **Duplicate and invalid import rows:** test data for ingestion
    validation; these must not contaminate the clean demo dataset.

### 11.3 Synthetic data labelling

-   Mark all generated records as synthetic in the source metadata.
-   Use fictional merchant names and fictional references.
-   Do not use real UPI IDs, phone numbers, bank details, or customer
    identities.
-   Do not describe synthetic records as actual Paytm merchant
    transactions.
-   Keep fixture generation deterministic so repeated runs produce the
    same expected results.

### 11.4 Fixture volume

The exact record count is a performance and demo decision, not a
business fact. Start with a small, reviewable fixture sufficient to
cover all required journeys. Increase volume only when testing
pagination, performance, or forecasting needs.

## 12. Example logical records

The following examples are illustrative synthetic records, not real
Paytm data and not final database/API schemas. Field names are logical
and may be refined during database and contract design.

### 12.1 Merchant example

``` json
{
  "merchant_id": "merchant_demo_001",
  "display_name": "Rajesh Grocery",
  "business_type": "grocery",
  "currency_code": "INR",
  "timezone": "Asia/Kolkata"
}
```

### 12.2 Transaction example

``` json
{
  "transaction_id": "txn_demo_0001",
  "merchant_id": "merchant_demo_001",
  "source_transaction_id": "synthetic_ref_0001",
  "transaction_timestamp": "2026-12-18T10:30:00+05:30",
  "amount": "1250.00",
  "currency_code": "INR",
  "transaction_status": "SUCCESS",
  "transaction_type": "PAYMENT",
  "payment_method": "UPI",
  "source_type": "synthetic_fixture",
  "source_record_reference": "fixture_v1:transactions:1"
}
```

### 12.3 Expense category example

``` json
{
  "category_id": "expense_category_001",
  "category_name": "Rent",
  "is_active": true,
  "display_order": 1
}
```

### 12.4 Expense example

``` json
{
  "expense_id": "expense_demo_0001",
  "merchant_id": "merchant_demo_001",
  "category_id": "expense_category_001",
  "amount": "15000.00",
  "currency_code": "INR",
  "expense_date": "2026-12-01",
  "description": "Monthly shop rent",
  "source_type": "merchant_entered",
  "created_at": "2026-12-18T11:00:00+05:30"
}
```

### 12.5 Example limitations

-   The sample `timezone` value is illustrative; the team must confirm
    whether it is the default for the demo merchant.
-   The sample transaction status and type are proposed canonical
    values, not a provider contract.
-   The sample category is illustrative; the complete category taxonomy
    is not yet approved.
-   The sample expense fields do not settle whether description is
    mandatory or whether expenses can be edited/deleted.
-   Monetary amounts are represented as decimal strings in JSON examples
    to avoid floating-point ambiguity. The final API contract must
    preserve decimal-safe semantics.

## 13. Data import and processing expectations

The dataset pipeline must, at minimum:

1.  Read only an approved input file or fixture.
2.  Validate the file structure and schema version.
3.  Validate required fields and data types.
4.  Normalise timestamps using an approved timezone rule.
5.  Parse monetary values without binary floating-point conversion.
6.  Map source transaction statuses to approved canonical statuses.
7.  Detect duplicate records using an approved deduplication key.
8.  Validate merchant references and category references.
9.  Preserve provenance and source-record traceability.
10. Reject or quarantine invalid rows with actionable reasons.
11. Load valid records without mixing merchant ownership.
12. Produce an import summary with counts of accepted, rejected, and
    duplicate rows.

Detailed transformation order, code modules, retry behaviour, and error
handling belong in `DATA_PROCESSING_PIPELINE.md`.

## 14. Security and privacy requirements

-   Use synthetic or authorised anonymised data only.
-   Do not commit secrets or production credentials to the repository.
-   Do not include unnecessary personal data in fixtures, logs, prompts,
    or screenshots.
-   Enforce merchant ownership in backend queries and writes.
-   Validate all imported data before persistence.
-   Do not trust merchant identifiers supplied by the browser.
-   Do not send entire transaction histories to the LLM when a bounded
    aggregate is sufficient.
-   Do not include another merchant's records in prompts, tool results,
    error messages, or logs.
-   Keep development fixtures separate from any real or externally
    supplied dataset.

## 15. Open decisions

The following decisions must be approved before the related logic is
treated as final.

  ------------------------------------------------------------------------------------
  ID                Open decision           Why it matters      Blocks
  ----------------- ----------------------- ------------------- ----------------------
  DD-001            Confirm the actual      Determines          Import pipeline
                    input dataset/file and  available fields    
                    its                     and permitted use   
                    licence/authorisation                       

  DD-002            Confirm whether data is Determines          Dataset loading
                    synthetic, anonymised,  provenance and demo 
                    or a mixture            claims              

  DD-003            Confirm transaction     Determines          Analytics
                    status values and       collection          
                    source-to-canonical     calculations        
                    mapping                                     

  DD-004            Decide how refunds and  Prevents incorrect  Analytics
                    reversals are           collection totals   
                    represented and counted                     

  DD-005            Confirm transaction     Prevents period     Dashboard/comparison
                    timestamp timezone and  misclassification   
                    reporting boundaries                        

  DD-006            Confirm whether cash    Determines whether  AI question catalogue
                    transaction records are cash questions can  
                    included                be supported        

  DD-007            Approve expense         Controls form and   Expense UI/API
                    category taxonomy       breakdown           
                                            consistency         

  DD-008            Confirm required        Defines validation  Expense UI/API
                    expense fields and date and storage         
                    semantics                                   

  DD-009            Decide expense          Affects data        Scope/database
                    edit/delete support     lifecycle and       
                                            auditability        

  DD-010            Approve operating       Prevents misleading Dashboard/AI
                    surplus estimate        financial claims    
                    formula and exclusions                      

  DD-011            Confirm whether a safe  Determines P1       P1 analytics
                    repeat-customer         feasibility and     
                    identifier exists       privacy             
                                            requirements        

  DD-012            Confirm whether         Determines P1       Forecasting
                    historical volume is    feasibility         
                    sufficient for                              
                    forecasting                                 

  DD-013            Confirm currency and    Determines          All financial
                    multi-currency policy   validation and      analytics
                                            aggregation         
  ------------------------------------------------------------------------------------

Do not fill these gaps using assumptions hidden in code. Record each
decision and approval in the relevant source document.

## 16. Definition of done

The dataset specification is ready for implementation when:

-   [ ] The source dataset or synthetic fixture format is selected and
    documented.
-   [ ] Merchant, transaction, category, and expense logical fields are
    reviewed.
-   [ ] Canonical transaction status mapping is approved.
-   [ ] Refund/reversal treatment is approved or explicitly excluded
    from the MVP dataset.
-   [ ] Currency, timezone, and reporting-period rules are agreed.
-   [ ] Expense category taxonomy and required form fields are approved.
-   [ ] Provenance labels are represented in the data model.
-   [ ] Synthetic fixtures include at least two merchants and the
    required edge cases.
-   [ ] Data validation and rejection rules are documented.
-   [ ] No unapproved production integration or personal data is
    assumed.

## 17. Mandatory instruction for AI-assisted development

When generating datasets, import scripts, models, or analytics from this
document:

1.  Treat this document as a logical specification, not permission to
    invent missing source fields.
2.  Do not claim synthetic data is live Paytm data.
3.  Do not fabricate customer identities, cash records, payment sources,
    or merchant activity.
4.  Do not silently map unknown transaction statuses or expense
    categories.
5.  Do not use floating-point arithmetic for monetary values.
6.  Do not change the approved transaction inclusion, refund, or period
    rules.
7.  Preserve provenance through ingestion, storage, analytics, and AI
    responses.
8.  Enforce merchant ownership on every record and query.
9.  Treat all open decisions as unresolved until approved.
10. If the actual input dataset differs from this logical specification,
    report the mismatch and propose a reviewed mapping before changing
    the pipeline.

------------------------------------------------------------------------

**Document end --- MI-DATA-004**
