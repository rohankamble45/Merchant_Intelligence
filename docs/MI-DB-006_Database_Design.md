# Merchant Intelligence --- Database Design

  -----------------------------------------------------------------------
  Field                               Value
  ----------------------------------- -----------------------------------
  Document ID                         MI-DB-006

  Version                             0.1

  Status                              Draft for team review

  Product                             Paytm Merchant Intelligence

  Team                                Finvision

  Team members                        Rohan K, Sheetal Pawar

  Date                                19 December 2026

  Depends on                          MI-PRD-001; MI-SCOPE-002;
                                      MI-JOURNEY-003; MI-DATA-004;
                                      MI-DICT-005
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 1. Purpose

This document proposes the relational database design for the Merchant
Intelligence MVP. It translates the logical datasets and fields into a
practical persistence model for a modular-monolith application.

It covers:

-   Core entities and their relationships.
-   Proposed tables and columns.
-   Primary keys, foreign keys, and uniqueness constraints.
-   Indexing and query patterns.
-   Merchant-level data isolation.
-   Data integrity and migration expectations.
-   Decisions that must be approved before implementation.

This is a proposed MVP design, not a claim about Paytm's internal
database or production architecture. It must be checked against the
actual approved dataset before source ingestion is implemented.

## 2. Design principles

1.  **Keep the MVP relational and simple:** use PostgreSQL with a small
    number of well-defined tables.
2.  **Enforce ownership in the data layer:** every merchant-owned row
    carries `merchant_id`.
3.  **Use backend-derived identity:** never accept a browser-supplied
    merchant ID as proof of access.
4.  **Use exact money types:** store monetary values in `NUMERIC`, not
    floating-point columns.
5.  **Preserve provenance:** distinguish imported transactions,
    synthetic fixtures, and merchant-entered expenses.
6.  **Avoid premature complexity:** do not introduce microservices,
    event sourcing, or a warehouse for this prototype without a
    demonstrated requirement.
7.  **Make financial rules explicit:** status, refund, reversal,
    timezone, and period semantics belong in approved backend logic.
8.  **Keep schema changes versioned:** use database migrations; do not
    rely on ad hoc manual schema edits.

## 3. Proposed technology

  -----------------------------------------------------------------------
  Area                    Proposal                Notes
  ----------------------- ----------------------- -----------------------
  Database                PostgreSQL              Relational integrity,
                                                  decimal numeric types,
                                                  indexes

  Backend                 Python + FastAPI        Owns validation,
                                                  identity scope,
                                                  calculations, and
                                                  persistence

  ORM / SQL layer         SQLAlchemy              Use migrations for
                                                  schema evolution

  Migrations              Alembic                 Version-controlled
                                                  schema changes

  Money                   `NUMERIC(14,2)`         Precision and currency
                          proposed                policy must be approved

  Primary keys            UUID proposed           Generate server-side

  Timestamps              `TIMESTAMPTZ`           Store unambiguous
                                                  instants; reporting
                                                  timezone remains
                                                  merchant-configured

  Local development       Docker Compose          Reproducible
                                                  application/database
                                                  setup
  -----------------------------------------------------------------------

The proposed precision `NUMERIC(14,2)` is a starting point for an
INR-only demo, not a final multi-currency decision. Confirm maximum
values and currency precision before migration creation.

## 4. Entity relationship model

``` text
merchants
   |
   | 1
   |----------------------< transactions
   |
   |----------------------< expenses >---------------- expense_categories
   |
   |----------------------< demo_sessions (optional implementation detail)

dataset_imports (optional ingestion metadata)
   |
   |----------------------< transaction import references
```

Core relationships:

-   One merchant has many transactions.
-   One merchant has many expenses.
-   One expense category can be referenced by many expenses.
-   Each expense belongs to one merchant and one category.
-   Imported transaction provenance may refer to a dataset import.
-   Demo session persistence is an implementation detail and must not be
    used to weaken merchant ownership checks.

## 5. Proposed schema

The SQL below is illustrative PostgreSQL DDL. It is not ready to execute
until open decisions are approved and the actual dataset is inspected.
The team may adapt naming and field types during implementation, but
changes must be reviewed and reflected in this document.

### 5.1 `merchants`

Stores the demo merchant/business context.

  Column          Type                              Null Description
  --------------- -------------- ----------------------- ----------------------------
  id              UUID                                No Primary key
  display_name    VARCHAR(120)                        No Merchant-facing name
  business_type   VARCHAR(60)                         No Approved business category
  currency_code   CHAR(3)                             No Proposed default `INR`
  timezone        VARCHAR(64)      Yes, pending decision Reporting timezone
  created_at      TIMESTAMPTZ                         No Creation timestamp

``` sql
CREATE TABLE merchants (
    id UUID PRIMARY KEY,
    display_name VARCHAR(120) NOT NULL,
    business_type VARCHAR(60) NOT NULL,
    currency_code CHAR(3) NOT NULL DEFAULT 'INR',
    timezone VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### 5.2 `expense_categories`

Stores the approved category reference list.

  Column          Type             Null Description
  --------------- -------------- ------ -------------------------------------
  id              UUID               No Primary key
  category_key    VARCHAR(60)        No Stable machine-readable key
  category_name   VARCHAR(100)       No Merchant-facing label
  is_active       BOOLEAN            No Whether selectable for new expenses
  display_order   INTEGER            No UI order
  created_at      TIMESTAMPTZ        No Creation timestamp

``` sql
CREATE TABLE expense_categories (
    id UUID PRIMARY KEY,
    category_key VARCHAR(60) NOT NULL UNIQUE,
    category_name VARCHAR(100) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    display_order INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_expense_categories_display_order
        CHECK (display_order >= 0)
);
```

The final category values must be approved. Do not seed guessed
categories into the production-facing application configuration.

### 5.3 `transactions`

Stores payment transaction records supplied by an approved dataset or
synthetic fixture.

  --------------------------------------------------------------------------------------
  Column                    Type                              Null Description
  ------------------------- ---------------- --------------------- ---------------------
  id                        UUID                                No Internal primary key

  merchant_id               UUID                                No Owning merchant

  source_transaction_id     VARCHAR(160)                       Yes Source-provided
                                                                   transaction reference

  occurred_at               TIMESTAMPTZ                         No Transaction instant

  amount                    NUMERIC(14,2)                       No Exact transaction
                                                                   amount

  currency_code             CHAR(3)                             No Currency

  status                    VARCHAR(20)                         No Canonical transaction
                                                                   status

  transaction_type          VARCHAR(40)                        Yes Source-mapped type

  payment_method            VARCHAR(40)                        Yes Source-provided
                                                                   payment method

  source_type               VARCHAR(30)                         No `synthetic_fixture`
                                                                   or
                                                                   `authorised_import`

  source_record_reference   VARCHAR(200)                       Yes Import/fixture trace
                                                                   reference

  created_at                TIMESTAMPTZ                         No Internal record
                                                                   creation time
  --------------------------------------------------------------------------------------

``` sql
CREATE TABLE transactions (
    id UUID PRIMARY KEY,
    merchant_id UUID NOT NULL REFERENCES merchants(id),
    source_transaction_id VARCHAR(160),
    occurred_at TIMESTAMPTZ NOT NULL,
    amount NUMERIC(14,2) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    status VARCHAR(20) NOT NULL,
    transaction_type VARCHAR(40),
    payment_method VARCHAR(40),
    source_type VARCHAR(30) NOT NULL,
    source_record_reference VARCHAR(200),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT ck_transactions_amount_nonnegative
        CHECK (amount >= 0),
    CONSTRAINT ck_transactions_status
        CHECK (status IN (
            'SUCCESS', 'FAILED', 'PENDING',
            'REFUNDED', 'REVERSED', 'UNKNOWN'
        )),
    CONSTRAINT ck_transactions_source_type
        CHECK (source_type IN ('synthetic_fixture', 'authorised_import'))
);
```

**Important unresolved issue:** the non-negative amount constraint
assumes refunds/reversals are represented through status or linked
records rather than negative transaction amounts. If the approved source
convention uses negative adjustment rows, this constraint and the model
must be revised before migration.

A source transaction ID may not be globally unique across merchants or
imports. Do not add a uniqueness constraint until the source's
identifier semantics and deduplication strategy are confirmed.

### 5.4 `expenses`

Stores expenses entered by a merchant or inserted as synthetic demo
fixtures.

  -------------------------------------------------------------------------------
  Column            Type                              Null Description
  ----------------- ---------------- --------------------- ----------------------
  id                UUID                                No Primary key

  merchant_id       UUID                                No Owning merchant

  category_id       UUID                                No Expense category

  amount            NUMERIC(14,2)                       No Exact expense amount

  currency_code     CHAR(3)                             No Currency

  expense_date      DATE                                No Business date of
                                                           expense

  description       VARCHAR(500)                       Yes Merchant description

  source_type       VARCHAR(30)                         No `merchant_entered` or
                                                           `synthetic_fixture`

  idempotency_key   VARCHAR(100)                       Yes Duplicate-submission
                                                           protection key

  created_at        TIMESTAMPTZ                         No Creation timestamp

  updated_at        TIMESTAMPTZ                        Yes Update timestamp if
                                                           editing is approved
  -------------------------------------------------------------------------------

``` sql
CREATE TABLE expenses (
    id UUID PRIMARY KEY,
    merchant_id UUID NOT NULL REFERENCES merchants(id),
    category_id UUID NOT NULL REFERENCES expense_categories(id),
    amount NUMERIC(14,2) NOT NULL,
    currency_code CHAR(3) NOT NULL,
    expense_date DATE NOT NULL,
    description VARCHAR(500),
    source_type VARCHAR(30) NOT NULL,
    idempotency_key VARCHAR(100),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ,
    CONSTRAINT ck_expenses_amount_positive
        CHECK (amount > 0),
    CONSTRAINT ck_expenses_source_type
        CHECK (source_type IN ('merchant_entered', 'synthetic_fixture'))
);
```

For duplicate protection, a merchant-scoped unique constraint may be
added after the API idempotency strategy is approved:

``` sql
CREATE UNIQUE INDEX uq_expenses_merchant_idempotency
ON expenses (merchant_id, idempotency_key)
WHERE idempotency_key IS NOT NULL;
```

The API must define how keys are generated, how long they remain valid,
and what response is returned for a repeated request.

### 5.5 `dataset_imports` (conditional)

Use this table only if the MVP actually imports external or versioned
fixture files and needs persistent import audit metadata. It is not
required merely to load a small static fixture during development.

  --------------------------------------------------------------------------------
  Column                Type                              Null Description
  --------------------- ---------------- --------------------- -------------------
  id                    UUID                                No Import identifier

  dataset_name          VARCHAR(120)                        No Logical dataset
                                                               name

  dataset_version       VARCHAR(60)                         No Dataset/fixture
                                                               version

  source_type           VARCHAR(30)                         No Synthetic or
                                                               authorised import

  schema_version        VARCHAR(60)                         No Input schema
                                                               version

  record_count          INTEGER                             No Number of source
                                                               records

  accepted_count        INTEGER                             No Accepted rows

  rejected_count        INTEGER                             No Rejected rows

  duplicate_count       INTEGER                             No Duplicate rows

  timezone_assumption   VARCHAR(64)                        Yes Source timestamp
                                                               assumption

  notes                 TEXT                               Yes Non-sensitive
                                                               limitations/notes

  created_at            TIMESTAMPTZ                         No Import timestamp
  --------------------------------------------------------------------------------

Do not store raw credentials, access tokens, or unnecessary personal
data in import metadata.

## 6. Relationships and integrity constraints

### 6.1 Foreign keys

-   `transactions.merchant_id` references `merchants.id`.
-   `expenses.merchant_id` references `merchants.id`.
-   `expenses.category_id` references `expense_categories.id`.

Foreign keys prevent orphan records but do not, by themselves, prevent a
user from reading another merchant's records. Merchant isolation must be
enforced in backend query logic and tested.

### 6.2 Merchant/category consistency

The proposed global category table allows the same approved category
taxonomy to be used by all merchants. If categories later become
merchant-specific, the schema must change to include category ownership
and enforce that an expense's merchant and category belong together.

Do not implement merchant-specific categories without an approved
product requirement.

### 6.3 Deletion policy

The MVP should avoid cascading deletion of financial records by default.
Merchant deletion, transaction deletion, expense deletion, and category
deletion policies require explicit approval.

For category lifecycle, prefer marking a category inactive rather than
deleting a category referenced by historical expenses.

## 7. Indexing strategy

Create indexes for actual query patterns, not speculatively for every
column.

Proposed initial indexes:

``` sql
CREATE INDEX ix_transactions_merchant_occurred_at
ON transactions (merchant_id, occurred_at DESC);

CREATE INDEX ix_transactions_merchant_status_occurred_at
ON transactions (merchant_id, status, occurred_at DESC);

CREATE INDEX ix_expenses_merchant_expense_date
ON expenses (merchant_id, expense_date DESC);

CREATE INDEX ix_expenses_merchant_category_date
ON expenses (merchant_id, category_id, expense_date);
```

Index decisions should be revisited after representative queries and
fixture sizes are known. Avoid adding indexes that slow writes without
measurable query benefit.

## 8. Merchant data isolation

### 8.1 Mandatory application-level rule

Every query against merchant-owned data must include the merchant
identity resolved from the authenticated backend session.

Conceptual example:

``` python
# merchant_id must come from the authenticated server-side context.
transactions = (
    db.query(Transaction)
    .filter(Transaction.merchant_id == authenticated_merchant_id)
    .all()
)
```

Never use a merchant ID from request JSON, query parameters, or browser
state as the authoritative access-control value.

### 8.2 Optional PostgreSQL row-level security

PostgreSQL Row-Level Security (RLS) may provide defence in depth, but it
adds connection/session configuration requirements. For the MVP,
application-level scoping and automated cross-merchant tests are
mandatory. RLS should be adopted only if the team can correctly set and
clear the merchant context for every database transaction and
connection-pool reuse path.

If RLS is enabled:

-   Use a non-owner application database role subject to policies.
-   Set merchant context transaction-locally.
-   Ensure pooled connections cannot retain a prior request's context.
-   Test missing context, invalid context, and cross-merchant access.
-   Do not assume RLS is effective when queries run as a superuser or
    table owner with bypass privileges.

### 8.3 Required negative tests

-   Merchant A cannot list Merchant B's transactions.
-   Merchant A cannot retrieve Merchant B's expense by ID.
-   Merchant A cannot update or delete Merchant B's expense if such
    operations are later approved.
-   Merchant A's AI analytics tools cannot aggregate Merchant B's
    records.
-   Changing a client-supplied merchant identifier does not change
    server-side scope.

## 9. Financial data integrity

-   Use `NUMERIC` for monetary columns and Python `Decimal` in
    application calculations.
-   Never sum values after converting them to binary floating point.
-   Keep currency attached to every monetary record.
-   Do not aggregate different currencies without an approved conversion
    method.
-   Apply transaction inclusion, refund, and reversal rules in one
    shared backend analytics layer.
-   Keep recorded expenses distinct from other cost types.
-   Do not persist an "actual profit" field derived only from payment
    collections and manually entered expenses.
-   If operating surplus estimate is approved, calculate it in backend
    code and label it as an estimate with its inclusion rules.
-   Ensure category totals reconcile with the expense total for the same
    merchant, period, currency, and inclusion rules.

## 10. Query patterns the schema must support

The initial schema must support:

1.  Retrieve a merchant's transactions for a date range.
2.  Retrieve successful transaction aggregates for a date range under
    approved status/refund rules.
3.  Retrieve a merchant's expenses for a date range.
4.  Aggregate expenses by category for a date range.
5.  Compare two reporting periods for an approved metric.
6.  Retrieve a transaction or expense by ID while enforcing merchant
    ownership.
7.  Insert an expense with duplicate-submission protection.
8.  Run equivalent analytics for a second merchant without leaking
    records to the first.

All date-range queries must use the agreed timezone and boundary
convention. Do not finalise SQL date filters until the reporting-period
rule is approved.

## 11. ORM and application-layer expectations

Suggested SQLAlchemy model conventions:

-   Use explicit model classes and typed columns.
-   Define foreign keys and relationships clearly.
-   Keep database models separate from API request/response schemas.
-   Keep financial calculation functions out of ORM model properties.
-   Put reusable merchant-scoped query logic in a service/repository
    layer.
-   Use transactions for multi-step writes.
-   Roll back failed writes.
-   Use Alembic migrations for schema changes.
-   Avoid dynamic SQL built from user input.
-   Keep database credentials in environment configuration, never source
    control.

The exact code structure belongs in `SYSTEM_ARCHITECTURE.md` and
`CODING_STANDARDS.md`.

## 12. Migration and seed-data strategy

1.  Create the initial schema through a versioned Alembic migration.
2.  Seed only team-approved expense categories.
3.  Load synthetic merchants and records through a repeatable
    fixture/seed script.
4.  Keep seed scripts idempotent or provide a clear reset procedure.
5.  Ensure the second merchant fixture is present in automated isolation
    tests.
6.  Never run destructive reset scripts against an unapproved or
    production database.
7.  Do not modify the schema manually without creating a corresponding
    migration.
8.  Record migration and fixture versions in the repository.

## 13. Backup, reset, and demo environment

For a local hackathon MVP:

-   Document how to start and stop PostgreSQL.
-   Document how to apply migrations.
-   Document how to seed the demo data.
-   Document how to reset the local demo database safely.
-   Keep any optional backup/export outside the application repository
    if it contains sensitive information.
-   Use synthetic data for demonstrations unless the team has explicit
    authorisation for another dataset.

Production-grade backup, disaster recovery, high availability, and
retention policies are outside the current MVP unless the scope changes.

## 14. Open decisions

  -----------------------------------------------------------------------
  ID                      Decision                Why it matters
  ----------------------- ----------------------- -----------------------
  DB-001                  Inspect and map the     Confirms transaction
                          actual approved source  columns and source
                          dataset                 references

  DB-002                  Approve UUID generation ORM and API consistency
                          and ID format           

  DB-003                  Approve monetary        `NUMERIC` precision and
                          precision and currency  validation
                          policy                  

  DB-004                  Approve refund/reversal Transaction constraints
                          representation and      and analytics
                          amount sign convention  

  DB-005                  Approve merchant        Date-range queries
                          timezone and reporting  
                          boundaries              

  DB-006                  Approve expense         Reference data and
                          category taxonomy and   foreign keys
                          category lifecycle      

  DB-007                  Approve expense         Update timestamps and
                          edit/delete behaviour   deletion policy

  DB-008                  Approve idempotency-key Duplicate expense
                          lifecycle and API       prevention
                          behaviour               

  DB-009                  Decide whether          Whether
                          persistent import       `dataset_imports` is
                          metadata is needed      implemented

  DB-010                  Decide whether          Defence-in-depth
                          PostgreSQL RLS is       isolation
                          feasible for the        
                          prototype               

  DB-011                  Confirm whether         Relationship design
                          categories are global   
                          or merchant-specific    

  DB-012                  Approve retention and   Operational safety
                          reset expectations for  
                          demo data               
  -----------------------------------------------------------------------

Do not silently resolve these decisions in migrations or application
code.

## 15. Definition of done

-   [ ] The proposed tables and relationships are reviewed against the
    actual dataset.
-   [ ] Financial precision and currency rules are approved.
-   [ ] Refund/reversal representation is approved.
-   [ ] Timezone and reporting-period rules are approved.
-   [ ] Expense categories and lifecycle are approved.
-   [ ] Idempotent expense creation strategy is defined.
-   [ ] Merchant scoping is implemented and covered by automated
    negative tests.
-   [ ] Initial indexes are justified by actual query patterns.
-   [ ] Schema changes are managed through Alembic migrations.
-   [ ] Synthetic seed data is repeatable and includes at least two
    merchants.
-   [ ] No unapproved production data or integration is assumed.

## 16. Mandatory instruction for AI-assisted development

When implementing the database from this document:

1.  Treat the SQL as a reviewed proposal, not an instruction to run
    every statement unchanged.
2.  Inspect the approved dataset and reconcile source fields before
    building import models.
3.  Do not invent columns or business rules to make code compile.
4.  Do not weaken merchant isolation for convenience.
5.  Use decimal-safe types and calculations for all monetary values.
6.  Do not add cascades, deletion behaviour, or RLS without
    understanding and testing their consequences.
7.  Use Alembic migrations; do not rely on `create_all()` as the
    production schema-management strategy.
8.  Keep API schemas, ORM models, and domain calculations separate.
9.  Treat all open decisions as unresolved until the team approves them.
10. If the proposed schema conflicts with the actual data or another
    approved document, report the conflict and request a decision before
    changing the design.

------------------------------------------------------------------------

**Document end --- MI-DB-006**
