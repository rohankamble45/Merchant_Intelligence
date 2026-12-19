# MI-PIPE-007 --- Data Processing Pipeline

  -----------------------------------------------------------------------
  Document control                    Value
  ----------------------------------- -----------------------------------
  Document ID                         MI-PIPE-007

  Product                             Paytm Merchant Intelligence

  Team                                Finvision

  Version                             0.1

  Status                              Draft for team review

  Date                                19 December 2026

  Depends on                          MI-PRD-001, MI-SCOPE-002,
                                      MI-JOURNEY-003, MI-DATA-004,
                                      MI-DICT-005, MI-DB-006
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 1. Purpose

This document defines how source data enters the Merchant Intelligence
MVP, is validated and transformed, and is safely persisted for
analytics.

It establishes a controlled, repeatable pipeline for transaction
datasets. It also defines the separate write path for merchant-entered
expenses and the read path used by analytics.

The pipeline must not assume access to Paytm production systems or
undocumented provider formats. The actual input dataset and its schema
must be inspected and approved before implementation.

## 2. Scope

### In scope

-   Local ingestion of an approved transaction dataset.
-   Input file and schema validation.
-   Parsing, normalisation and field mapping through explicit
    configuration.
-   Monetary and timestamp validation.
-   Approved transaction-status mapping.
-   Merchant association and isolation.
-   Duplicate detection using an approved strategy.
-   Row-level rejection or quarantine with actionable reasons.
-   Safe database loading and reconciliation.
-   Data provenance and processing audit records.
-   Backend validation and persistence of manually entered expenses.

### Out of scope

-   Live Paytm API integration.
-   Scraping or importing data from other UPI applications.
-   Automatic discovery of undocumented source fields.
-   Inferring cash transactions that are not present in an authorised
    source.
-   Automatically changing business definitions or financial
    calculations.
-   LLM-based data cleaning, transaction classification or financial
    calculation.
-   Building a distributed streaming or microservices ingestion platform
    for the MVP.

## 3. Processing principles

1.  **Preserve source meaning.** Do not reinterpret source values
    without an approved mapping rule.
2.  **Validate before loading.** Invalid records must not silently enter
    analytics tables.
3.  **Use deterministic transformations.** The same input and
    configuration should produce the same result.
4.  **Use decimal arithmetic for money.** Do not use binary
    floating-point values for monetary calculations.
5.  **Make re-runs safe.** Reprocessing an input must not create
    duplicate financial records.
6.  **Keep provenance.** A stored value must be traceable to its source
    or to a merchant-entered action.
7.  **Separate facts from estimates.** Imported transactions and
    recorded expenses are observations; forecasts and derived estimates
    must remain labelled.
8.  **Fail visibly.** Report rejected rows and processing failures;
    never silently discard data.
9.  **Enforce merchant boundaries.** Every persisted and queried
    business record must be associated with the correct merchant.
10. **Do not invent source contracts.** File formats, columns, status
    values, identifiers and timestamp semantics require evidence and
    approval.

## 4. Pipeline overview

``` text
Approved input file
       |
       v
Discover and read file
       |
       v
File / schema validation
       |
       v
Parse rows and source values
       |
       v
Apply approved field mappings
       |
       v
Normalise and validate records
       |
       +------ invalid rows ------> Rejection report / quarantine
       |
       v
Duplicate and merchant checks
       |
       v
Transactional database load
       |
       v
Post-load reconciliation
       |
       v
Import summary and audit record
       |
       v
Analytics read models / backend queries
```

This is a logical flow, not a requirement to create separate services or
infrastructure components. For the MVP, it can be implemented as modules
within the backend application.

## 5. Input source contract

### 5.1 Approved input

The MVP may use synthetic data or an authorised, anonymised dataset. The
team must record the source and confirm that it is permitted for the
hackathon prototype.

Before implementing an importer, document:

-   File name and format.
-   Dataset owner/source and authorisation status.
-   Schema or header row.
-   Character encoding and delimiter, if applicable.
-   Required and optional fields.
-   Unique source identifiers, if provided.
-   Currency and amount representation.
-   Timestamp format and timezone semantics.
-   Status values and their meanings.
-   Merchant identifier semantics.
-   Refund, reversal and adjustment representation.
-   Any known missing, malformed or inconsistent values.

### 5.2 Supported formats

The implementation must support only the format or formats explicitly
selected after inspecting the actual dataset. CSV may be used if the
approved source is CSV; JSON may be used if the approved source is JSON.
Do not build speculative format support.

### 5.3 Mapping configuration

Source-to-canonical mappings must be explicit and version-controlled. A
mapping configuration should define:

-   Source column or JSON path.
-   Canonical field.
-   Parsing rule.
-   Required/optional status.
-   Allowed values or validation rule.
-   Transformation rule, if any.

Unknown columns may be reported, but must not be assigned business
meaning automatically. Missing required fields must cause the relevant
row or file to fail validation.

## 6. Processing layers

Use a lightweight logical separation:

  -----------------------------------------------------------------------
  Layer                   Responsibility          MVP implementation
  ----------------------- ----------------------- -----------------------
  Source                  Original approved input Original local file,
                                                  retained according to
                                                  team policy

  Parsed                  Values read from the    In-memory row
                          source                  representation

  Validated               Parsed records that     In-memory canonical
                          pass defined checks     records

  Rejected                Records that cannot     Structured rejection
                          safely be loaded        report; persistent
                                                  quarantine only if
                                                  needed

  Loaded                  Accepted canonical      PostgreSQL tables
                          records                 defined in MI-DB-006
  -----------------------------------------------------------------------

A separate staging database or data lake is not required for the MVP. Do
not introduce additional infrastructure unless actual dataset size or
recovery requirements justify it.

## 7. Ingestion workflow

### Stage 1 --- Discover and read input

-   Accept only an explicitly configured input path or upload.
-   Confirm the file exists and is readable.
-   Enforce an approved file-size limit once the team sets one.
-   Record file name, file size, processing start time and mapping
    version.
-   Do not execute macros, scripts or embedded content from input files.
-   Treat all source content as untrusted data.

### Stage 2 --- Validate file and schema

-   Confirm the file format matches the configured format.
-   Validate encoding and structural integrity.
-   Confirm required headers or JSON paths exist.
-   Detect duplicate headers and malformed rows.
-   Check that the file is not empty.
-   Reject a structurally invalid file before database writes.

A file-level failure must produce a clear error and must not partially
load records.

### Stage 3 --- Parse rows and types

-   Parse each row independently where possible.
-   Preserve the original row number or source record locator.
-   Preserve original source values in the processing context for
    diagnostics.
-   Parse identifiers as strings unless the approved schema defines
    another type.
-   Parse dates and timestamps using an explicit format.
-   Parse money directly into a decimal representation.
-   Do not silently coerce malformed values to zero, null or a default
    status.

### Stage 4 --- Apply approved field mappings

Map source fields to the canonical fields defined in MI-DICT-005 and
MI-DB-006.

Examples of canonical concepts include:

-   Merchant identifier.
-   Source transaction identifier.
-   Transaction timestamp.
-   Amount and currency.
-   Transaction status.
-   Transaction type or direction, if present in the approved schema.
-   Description or reference, if available and permitted.

The examples above do not assert that every source contains these
fields. If a required canonical field cannot be populated from the
source, stop and resolve the data-contract gap rather than inventing a
value.

### Stage 5 --- Normalise values

Normalisation may include:

-   Trimming surrounding whitespace from text fields.
-   Applying an approved case-normalisation rule to controlled values.
-   Converting timestamps to a consistent stored representation after
    timezone semantics are confirmed.
-   Converting monetary strings to `Decimal`.
-   Mapping source statuses to canonical statuses using an approved
    lookup table.
-   Normalising identifiers only where the source contract explicitly
    permits it.

Do not remove meaningful leading zeros from identifiers. Do not infer
missing timestamps, amounts, currencies, merchant identities or
statuses.

### Stage 6 --- Validate canonical records

Run field-level and cross-field validation before loading.

Examples:

-   Required identifiers are present.
-   Amount is parseable and conforms to the approved sign convention.
-   Currency is present and supported by the MVP configuration.
-   Timestamp is valid and interpretable under the approved timezone
    rule.
-   Status maps to an approved canonical status.
-   Merchant reference resolves to an authorised merchant.
-   Source identifier uniqueness is checked using the approved
    deduplication policy.
-   Refund and reversal records conform to the approved representation.

A record that fails a critical validation must not be loaded as a normal
transaction.

### Stage 7 --- Resolve merchant association

-   Resolve each record to a merchant using the approved
    source-to-merchant mapping.
-   Do not trust a client-supplied merchant ID as proof of
    authorisation.
-   Do not assign unknown records to a default merchant.
-   Reject or quarantine records with missing or ambiguous merchant
    association.
-   Ensure the resolved merchant exists before inserting dependent
    records.

For the prototype, a controlled mapping file or configuration may be
used if approved by the team. Its exact format remains to be decided.

### Stage 8 --- Detect duplicates

Duplicate detection must use a documented key or deterministic
fingerprint approved after source inspection.

Potential source fields may include a provider transaction identifier,
but the team must not assume that such an identifier exists or is
globally unique.

Until a deduplication key is approved:

-   Do not invent a composite key.
-   Do not silently drop records that merely look similar.
-   Report possible duplicates for review.
-   Keep the importer from claiming idempotency that it cannot
    guarantee.

The final strategy must account for repeated imports, overlapping files,
source corrections and legitimate transactions with identical amounts
and timestamps.

### Stage 9 --- Load accepted records

-   Load accepted records through the backend data-access layer.
-   Use database transactions for a defined load unit.
-   Enforce foreign keys, unique constraints and check constraints.
-   Use parameterised queries or ORM operations.
-   Never concatenate untrusted source values into SQL.
-   Do not bypass database constraints to force a load.
-   Ensure a failed load can be rolled back or safely resumed according
    to the approved import strategy.

The team must choose whether the atomic load unit is the whole file or a
batch. The choice should be explicit and tested.

### Stage 10 --- Reconcile and report

Produce an import summary containing at least:

-   Input file identifier/name.
-   Processing status.
-   Total source rows observed.
-   Rows parsed.
-   Rows accepted.
-   Rows rejected or quarantined.
-   Duplicate count, if deduplication is implemented.
-   Rows inserted.
-   Rows updated, if updates are permitted.
-   Rows skipped, with a defined reason.
-   Processing start and completion timestamps.
-   Mapping/configuration version.
-   File-level errors and row-level rejection reasons.

The counts must reconcile. For example, parsed records must be accounted
for as accepted, rejected, or explicitly classified under another
approved outcome. Do not report a successful import if records were
silently lost.

## 8. Transformation rules

  -----------------------------------------------------------------------
  Data element            Required handling       Unresolved decision
  ----------------------- ----------------------- -----------------------
  Amount                  Parse as decimal;       Source sign convention
                          validate sign and       and permitted precision
                          precision               

  Currency                Preserve or map through Whether all records are
                          an approved currency    INR
                          rule                    

  Timestamp               Parse using a           Source timezone and
                          documented source       display timezone
                          format; store           
                          consistently            

  Status                  Map only through an     Actual source values
                          approved status map     and refund semantics

  Merchant                Resolve through an      Source merchant key and
                          authorised mapping      mapping mechanism

  Transaction ID          Preserve source         Uniqueness scope and
                          identifier without      missing-ID behaviour
                          destructive             
                          normalisation           

  Description             Preserve permitted      Field availability and
                          source text; sanitise   retention
                          only for display        

  Category                Do not infer expense    Whether transaction
                          categories from         categorisation is
                          transaction             required for MVP
                          descriptions unless     
                          separately approved     
  -----------------------------------------------------------------------

### 8.1 Money

-   Use `Decimal` in application code and `NUMERIC` in PostgreSQL.
-   Reject invalid monetary strings.
-   Do not round silently during ingestion.
-   Define rounding and precision rules before implementation.
-   Never use an LLM to parse, total or reconcile money.

### 8.2 Timestamps

-   Do not assume the source timestamp is UTC or India Standard Time.
-   Record the source format and timezone interpretation in the dataset
    contract.
-   Convert to the database storage convention only after interpretation
    is approved.
-   Use a consistent, documented timezone for user-facing date filters
    and reporting.
-   Treat ambiguous local timestamps as validation errors until a rule
    is agreed.

### 8.3 Statuses, refunds and reversals

MI-DATA-004 and MI-DICT-005 describe proposed canonical statuses. These
are not claims about an actual Paytm export or API.

Create a source-status mapping only after the source values and meanings
are verified. The mapping must define how successful, failed, pending,
refunded and reversed records affect analytics. Do not assume a refund
is represented as a negative transaction, a separate row or a status
change.

## 9. Data quality and error handling

### 9.1 Error categories

  -----------------------------------------------------------------------
  Category                Example                 Expected handling
  ----------------------- ----------------------- -----------------------
  File error              Unsupported format or   Fail the import; no
                          unreadable file         writes

  Schema error            Required column missing Fail the import; no
                                                  writes

  Parse error             Invalid decimal or      Reject affected row,
                          timestamp               unless the file
                                                  contract requires
                                                  all-or-nothing

  Validation error        Missing required        Reject affected row
                          identifier              

  Mapping error           Unknown source status   Reject or quarantine;
                                                  do not guess

  Merchant resolution     Merchant cannot be      Reject or quarantine
  error                   identified              

  Duplicate error         Record conflicts with   Apply approved
                          an existing source      deduplication policy;
                          record                  otherwise flag

  Database error          Constraint violation or Roll back the defined
                          connection failure      load unit and report
                                                  failure

  Reconciliation error    Counts do not balance   Mark import failed or
                                                  requiring investigation
  -----------------------------------------------------------------------

### 9.2 Rejection report

Each rejected row should include:

-   Source row number or record locator.
-   Canonical field, where applicable.
-   Stable error code.
-   Human-readable reason.
-   Safe diagnostic context.
-   Whether the row can be corrected and reprocessed.

Do not include unnecessary sensitive data in logs or reports. Avoid
copying full payment references or personal details into error messages.

### 9.3 Error thresholds

The team has not yet selected acceptable rejection thresholds. Do not
invent a percentage at which an import is considered successful. Define
the policy after reviewing the real dataset and demo requirements.

## 10. Idempotency and reprocessing

The importer must be designed for safe retries, but the exact mechanism
depends on the approved source identifiers and database constraints.

Before claiming idempotent behaviour, decide:

-   What uniquely identifies a source record.
-   Whether identifiers are unique per merchant, per source, or
    globally.
-   How overlapping files are handled.
-   Whether source records can be corrected after initial import.
-   Whether an import can update an existing record.
-   How a previously rejected row is reprocessed.
-   Whether a file-level checksum or import ID is needed.

Do not use amount + timestamp alone as a duplicate key unless the team
proves that this is valid for the source. Distinct legitimate
transactions may share both values.

A retry must not create duplicate financial totals. Re-run behaviour
must be covered by automated tests before the importer is used in the
demo.

## 11. Provenance and auditability

The system must distinguish at least:

1.  **Imported transaction data** --- sourced from an approved dataset.
2.  **Merchant-entered expense data** --- manually recorded by the
    merchant.
3.  **Derived analytics** --- calculated deterministically from stored
    records.
4.  **Forecast or estimate** --- modelled or inferred output, clearly
    labelled.

For each import run, retain enough metadata to identify the source file,
mapping version, processing time and outcome. Where practical, retain a
checksum of the input file. Do not retain raw files indefinitely without
a documented need and retention decision.

For each manually entered expense, retain the merchant association and
creation metadata supported by the database design. Do not represent a
manual expense as an imported Paytm transaction.

## 12. Logging, privacy and security

-   Treat input files and all row values as untrusted.
-   Validate file type and size.
-   Store input files only in an access-controlled location.
-   Do not expose local file paths or stack traces to the browser.
-   Do not log credentials, tokens, full sensitive payment details or
    unnecessary personal data.
-   Use parameterised database operations.
-   Enforce merchant scoping in backend queries and write operations.
-   Do not allow the LLM to access raw files, database credentials or
    unrestricted database queries.
-   Keep operational logs separate from user-facing error messages.
-   Apply a retention policy to source files, rejection reports and logs
    once agreed.
-   Use synthetic or properly anonymised data for development and
    demonstration.

## 13. Manual expense write path

Manual expenses are not transaction-import records. They enter through a
separate authenticated backend workflow.

``` text
Merchant submits expense form
          |
          v
Backend identifies authorised merchant
          |
          v
Validate amount, date, category and required fields
          |
          v
Apply approved category and currency rules
          |
          v
Persist expense with merchant association
          |
          v
Return saved expense / validation errors
```

Requirements:

-   Derive the merchant identity from the authenticated or controlled
    demo session, not from an untrusted request body.
-   Validate amount using decimal arithmetic.
-   Validate the selected category against configured categories.
-   Validate date and currency under approved rules.
-   Persist through the backend data-access layer.
-   Return clear validation errors.
-   Ensure one merchant cannot create, view, update or delete another
    merchant's expenses.
-   Record provenance as merchant-entered.
-   Editing and deletion behaviour must follow the decision recorded in
    the scope and database documents.

## 14. Analytics read path

Analytics is a read path over validated, persisted data. It is not part
of ingestion.

``` text
Dashboard / AI assistant request
             |
             v
Backend authenticates and scopes merchant
             |
             v
Approved analytics function
             |
             v
Deterministic database query and calculation
             |
             v
Structured result with period and provenance
             |
             v
Dashboard response or bounded LLM explanation
```

-   Analytics functions must apply merchant scoping server-side.
-   Financial totals must be calculated by deterministic backend code.
-   The LLM may explain approved structured results but must not
    calculate or modify them.
-   A result must identify its date range and relevant data basis.
-   Distinguish zero from missing data, unavailable data and query
    errors.
-   Do not label collections minus recorded expenses as actual profit.
-   Do not infer cash activity, external UPI activity or unrecorded
    expenses.

## 15. Testing strategy

Build fixtures from the approved dataset contract. Include at least two
merchants to test isolation.

### Required test scenarios

  -----------------------------------------------------------------------
  Test ID                 Scenario                Expected result
  ----------------------- ----------------------- -----------------------
  PIPE-T01                Valid input file        File passes structural
                                                  validation

  PIPE-T02                Unsupported or          Import fails without
                          unreadable file         database writes

  PIPE-T03                Required field missing  File fails schema
                          from schema             validation

  PIPE-T04                Invalid amount          Affected row is
                                                  rejected

  PIPE-T05                Invalid timestamp       Affected row is
                                                  rejected

  PIPE-T06                Unknown status value    No guessed status; row
                                                  is rejected or
                                                  quarantined

  PIPE-T07                Unknown merchant        Record is not assigned
                          mapping                 to a default merchant

  PIPE-T08                Duplicate source record Approved duplicate
                                                  policy is applied

  PIPE-T09                Same amount and         Distinct records are
                          timestamp, distinct     not incorrectly
                          source IDs              collapsed

  PIPE-T10                Re-run same input       No duplicate financial
                                                  totals

  PIPE-T11                Database failure during Defined transaction
                          load                    unit rolls back safely

  PIPE-T12                Reconciliation mismatch Import is not reported
                                                  as successful

  PIPE-T13                Merchant A attempts to  Access is denied
                          access Merchant B data  

  PIPE-T14                Manual expense with     Validation error; no
                          invalid amount/category invalid row persisted

  PIPE-T15                Manual expense from     Merchant boundary is
                          another merchant        enforced
                          context                 

  PIPE-T16                Empty valid dataset     Explicit empty-import
                                                  outcome; no fabricated
                                                  records
  -----------------------------------------------------------------------

Also test that rejection reports do not expose unnecessary sensitive
information and that the importer does not silently convert invalid
values to defaults.

## 16. Configuration and operational interface

The exact command names, CLI interface, upload mechanism and
configuration format are implementation decisions. They must be
documented after the team selects the implementation.

Expected configuration concepts:

-   Input source path or upload reference.
-   Input format.
-   Schema/mapping version.
-   Source-to-canonical field mapping.
-   Source-status mapping.
-   Merchant mapping.
-   Currency and timestamp interpretation.
-   Duplicate handling policy.
-   File-size and row-count limits.
-   Rejection and retention policy.

Do not invent commands, API endpoints, environment variable names or
configuration keys in implementation before they are agreed and
documented.

## 17. Open decisions

The following items require team approval before the corresponding
behaviour is finalised:

1.  What is the exact dataset file, format and authorised source?
2.  What are the actual source columns and data types?
3.  Which fields are mandatory for a valid transaction?
4.  What uniquely identifies a transaction, and what is its uniqueness
    scope?
5.  How are refunds, reversals and adjustments represented?
6.  What are the actual source status values and their meanings?
7.  What is the amount sign convention and permitted precision?
8.  Is every record denominated in INR, or are multiple currencies
    present?
9.  What timezone does the source timestamp represent?
10. How is a source merchant mapped to a demo merchant?
11. What is the approved duplicate and reprocessing policy?
12. Is the import atomic per file or per batch?
13. Which file formats must the MVP support?
14. What are the file-size and row-count limits?
15. What rejection threshold or policy determines import success?
16. How long should raw files, rejection reports and logs be retained?
17. Are transaction descriptions or references needed in the UI, and
    what data may they contain?
18. Are manual expenses editable or deletable in the MVP?

Do not resolve these decisions by assumption in code. Record approved
answers in the relevant source-of-truth documents and update this
document when necessary.

## 18. Definition of done

The data-processing pipeline is ready for MVP integration when:

-   [ ] The actual input dataset and its use are authorised.
-   [ ] The source schema is documented and reviewed.
-   [ ] Source-to-canonical mappings are explicit and
    version-controlled.
-   [ ] Money and timestamps are parsed using approved rules.
-   [ ] Status, refund and reversal handling is documented.
-   [ ] Merchant association is deterministic and secure.
-   [ ] Duplicate detection and re-run behaviour are tested.
-   [ ] Invalid rows are rejected or quarantined with reasons.
-   [ ] Database writes respect constraints and transaction boundaries.
-   [ ] Import counts reconcile and a clear summary is produced.
-   [ ] Provenance is retained.
-   [ ] Manual expenses use a separate validated write path.
-   [ ] Analytics reads are merchant-scoped and deterministic.
-   [ ] Required automated tests pass.
-   [ ] No undocumented source fields, APIs or business rules have been
    invented.

## 19. Mandatory instructions for AI coding tools

When implementing this document:

1.  Read MI-PRD-001 through MI-PIPE-007 before changing data-processing
    code.
2.  Treat approved documents and the inspected dataset as the source of
    truth.
3.  Do not invent source columns, identifiers, status values, APIs,
    endpoints, commands or business rules.
4.  If the dataset does not support a required field, stop and report
    the gap. Do not fabricate or infer the value.
5.  Do not silently alter the database schema or financial definitions.
6.  Use `Decimal` for money and the approved timestamp/timezone rules.
7.  Do not use an LLM to clean, classify, calculate or reconcile
    financial records unless a separately approved requirement
    explicitly allows a bounded use.
8.  Do not generate unrestricted SQL from source data or user prompts.
9.  Enforce merchant isolation on every read and write.
10. Make imports observable: provide row-level errors and reconciliation
    counts.
11. Add tests for every transformation, validation rule, duplicate
    policy and failure path.
12. Before making an unresolved design choice, list the options,
    trade-offs and required decision. Do not silently choose.
13. Keep implementation proportional to the MVP; do not introduce
    distributed infrastructure without a demonstrated need.
14. Update this document and related specifications when an approved
    contract or rule changes.

------------------------------------------------------------------------

**End of document --- MI-PIPE-007**
