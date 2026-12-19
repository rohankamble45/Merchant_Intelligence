# Merchant Intelligence --- Data Dictionary

  Field          Value
  -------------- -------------------------------------------------------
  Document ID    MI-DICT-005
  Version        0.1
  Status         Draft for team review
  Product        Paytm Merchant Intelligence
  Team           Finvision
  Team members   Rohan K, Sheetal Pawar
  Date           19 December 2026
  Depends on     MI-PRD-001; MI-SCOPE-002; MI-JOURNEY-003; MI-DATA-004

------------------------------------------------------------------------

## 1. Purpose

This document defines the meaning, logical type, nullability, validation
expectations, and ownership of the fields used by the Merchant
Intelligence MVP.

It complements `DATASET_SPECIFICATION.md`:

-   `DATASET_SPECIFICATION.md` defines the logical datasets and
    dataset-level requirements.
-   `DATA_DICTIONARY.md` defines individual fields and their meanings.
-   `DATABASE_DESIGN.md` will define physical tables, columns,
    constraints, and indexes.
-   `JSON_SCHEMA_SPECIFICATION.md` will define API and AI payload
    contracts.

This dictionary is a draft logical contract. It does not establish that
a field exists in an external Paytm dataset or API. Fields must be
mapped to the actual approved source before ingestion is implemented.

## 2. Conventions

### 2.1 Logical types

  -----------------------------------------------------------------------
  Type                                Meaning
  ----------------------------------- -----------------------------------
  String                              UTF-8 text identifier or label

  UUID                                Unique identifier represented in
                                      UUID format

  Decimal                             Exact base-10 monetary or numeric
                                      value; not binary floating point

  Integer                             Whole number

  Boolean                             `true` or `false`

  Date                                Calendar date without a time
                                      component

  Timestamp                           Date and time with an explicit
                                      timezone/offset or a documented UTC
                                      convention

  Enum                                Value selected from a controlled,
                                      approved set

  JSON object                         Structured object whose exact
                                      schema is separately defined
  -----------------------------------------------------------------------

### 2.2 Nullability

-   **Required:** must be present and valid for the record to be
    accepted.
-   **Conditional:** required only when the source or approved feature
    requires it.
-   **Optional:** may be absent or null; consumers must handle its
    absence.
-   **TBD:** team decision required before implementation.

### 2.3 General rules

1.  Persist monetary values using decimal-safe storage and arithmetic.
2.  Never parse money through binary floating-point if exact decimal
    parsing is available.
3.  Use stable identifiers for relationships; do not use display labels
    as foreign keys.
4.  Store timestamps with an explicit timezone/offset or normalise to
    UTC while preserving the source timezone assumption in import
    metadata.
5.  Do not silently replace unknown enum values with a valid value.
6.  Do not treat a missing value as zero unless the metric contract
    explicitly defines that behaviour.
7.  Do not expose internal source references or identifiers in the UI
    unless approved.
8.  All merchant-owned records must be scoped to the authenticated
    merchant on the backend.

## 3. Merchant fields

Dataset: `merchants`

  --------------------------------------------------------------------------------------
  Field           Logical     Nullability   Meaning            Validation /  Owner
                  type                                         constraints   
  --------------- ----------- ------------- ------------------ ------------- -----------
  merchant_id     UUID or     Required      Stable identifier  Unique,       Backend
                  String                    for a merchant     non-empty,    
                                                               immutable     
                                                               after         
                                                               creation      

  display_name    String      Required      Merchant-facing    Trim          Product /
                                            business name      whitespace;   merchant
                                                               non-empty;    
                                                               length limit  
                                                               to be set in  
                                                               API contract  

  business_type   Enum or     Required      Broad business     Use approved  Product
                  String                    category used by   values; do    
                                            the demo           not infer     
                                                               from          
                                                               transaction   
                                                               patterns      

  currency_code   String      Required      Currency used for  Proposed      Backend
                                            merchant financial default       
                                            records            `INR`;        
                                                               validate      
                                                               against       
                                                               approved      
                                                               currency      
                                                               policy        

  timezone        String      TBD           Timezone used for  Must be a     Product /
                                            reporting-period   valid         backend
                                            interpretation     configured    
                                                               timezone      
                                                               identifier    
                                                               once selected 

  created_at      Timestamp   Required      Time the merchant  Valid         Backend
                                            record was created timestamp;    
                                                               consistent    
                                                               storage       
                                                               convention    
  --------------------------------------------------------------------------------------

**Notes:** - `merchant_id` is an internal ownership key, not a value the
browser can use to select another merchant's data. - The demo merchant's
display name may be fictional. - Timezone must be resolved before
date-boundary calculations are finalised.

## 4. Transaction fields

Dataset: `transactions`

  ----------------------------------------------------------------------------------------------------
  Field                     Logical     Nullability   Meaning       Validation /           Owner
                            type                                    constraints            
  ------------------------- ----------- ------------- ------------- ---------------------- -----------
  transaction_id            UUID or     Required      Unique        Unique; non-empty      Backend
                            String                    internal                             
                                                      transaction                          
                                                      record                               
                                                      identifier                           

  merchant_id               UUID or     Required      Merchant that Must reference an      Backend
                            String                    owns the      existing merchant;     
                                                      transaction   server-side scope      
                                                                    enforced               

  source_transaction_id     String      Conditional   Identifier    Preserve only if       Data
                                                      assigned by   supplied and safe to   pipeline
                                                      the source    retain;                
                                                      system        source-specific        
                                                                    uniqueness rules TBD   

  transaction_timestamp     Timestamp   Required      Time the      Parseable; timezone    Data
                                                      transaction   interpretation         pipeline
                                                      occurred      documented             

  amount                    Decimal     Required      Transaction   Exact decimal; valid   Data
                                                      amount in the range and sign         pipeline
                                                      specified     convention to be       
                                                      currency      approved               

  currency_code             String      Required      Currency of   Must match approved    Data
                                                      the           currency policy        pipeline
                                                      transaction                          
                                                      amount                               

  transaction_status        Enum        Required      Canonical     Must map to approved   Data
                                                      status used   internal status values pipeline
                                                      by analytics                         

  transaction_type          Enum or     Conditional   Type of       Map only known source  Data
                            String                    transaction   values; unknown values pipeline
                                                      if supplied   must be handled        
                                                      by the source explicitly             

  payment_method            Enum or     Conditional   Payment       Do not infer missing   Data
                            String                    method if     method; allowed values pipeline
                                                      supplied by   depend on approved     
                                                      the source    source mapping         

  source_type               Enum        Required      Provenance    Proposed values:       Data
                                                      class of the  `synthetic_fixture`,   pipeline
                                                      transaction   `authorised_import`;   
                                                                    final enum to be       
                                                                    approved               

  source_record_reference   String      Conditional   Trace         Must not contain       Data
                                                      reference to  secrets or unnecessary pipeline
                                                      source        personal data          
                                                      file/row or                          
                                                      fixture                              
                                                      record                               

  created_at                Timestamp   Required      Time the      Valid timestamp;       Backend
                                                      internal      backend-owned          
                                                      record was                           
                                                      created or                           
                                                      ingested                             
  ----------------------------------------------------------------------------------------------------

### 4.1 Approved canonical transaction statuses (MI-D001)

These values are approved for internal normalisation by MI-D001. They are
not asserted to be external provider values; source mapping remains
source-dependent and requires approval.

  -----------------------------------------------------------------------
  Value                   Meaning                 Collection inclusion
  ----------------------- ----------------------- -----------------------
  `SUCCESS`               Event completed         Include an `INCOMING`
                          successfully            payment in gross only
                                                  once; include a linked
                                                  `REFUND` or `REVERSAL`
                                                  adjustment in its event
                                                  period

  `FAILED`                Transaction did not     Exclude from successful
                          complete                collections

  `PENDING`               Transaction outcome is  Exclude from collections;
                          not final               count separately for
                                                  incoming payments

  `REFUNDED`              Lifecycle status from   Do not treat as an
                          a source                adjustment event; require
                                                  normalized linked
                                                  `REFUND` event

  `PARTIALLY_REFUNDED`    Lifecycle status from   Require successful,
                          a source                Exclude status-only row;
                                                  mark result partial and
                                                  require normalized linked
                                                  `REFUND` event(s)

  `REVERSED`              Lifecycle status from   Require successful,
                          a source                linked `REVERSAL` event

  `UNKNOWN`               Source status could not Exclude and mark the
                          be mapped confidently   affected result partial
  -----------------------------------------------------------------------

Analytics use normalized event rows. Source lifecycle-status mapping is
still source-dependent and must be approved before importing real data.
An unsupported status representation is excluded and marks the result
partial; it is never inferred as an adjustment.

### 4.2 Approved amount sign convention (MI-D001)

Amounts are nonnegative magnitudes. `INCOMING`, `REFUND`, and `REVERSAL`
event types determine how an amount affects collections. Adjustment rows
must link to their original incoming event. Refund and reversal amounts
are subtracted once in the adjustment event's reporting period. Never
encode an adjustment as a negative amount.

P0 supports INR amounts with no more than two fractional digits. Reject
excess precision; do not round source or entered money. Sum with Decimal
without intermediate rounding. Comparison percentages use Decimal and
ROUND_HALF_UP to two places; a missing or zero comparison baseline has no
percentage value and includes a reason.

## 5. Expense category fields

Dataset: `expense_categories`

  --------------------------------------------------------------------------------------
  Field           Logical     Nullability   Meaning           Validation /   Owner
                  type                                        constraints    
  --------------- ----------- ------------- ----------------- -------------- -----------
  category_id     UUID or     Required      Stable category   Unique,        Backend
                  String                    identifier        non-empty,     
                                                              immutable      

  category_name   String      Required      Merchant-facing   Non-empty;     Product
                                            category label    unique among   
                                                              active         
                                                              categories     
                                                              unless         
                                                              otherwise      
                                                              approved       

  is_active       Boolean     Required      Whether the       Must be a      Product /
                                            category can be   boolean        backend
                                            selected for new                 
                                            expenses                         

  display_order   Integer     Optional      Preferred display Non-negative   UI /
                                            order in the UI   integer if     product
                                                              supplied       
  --------------------------------------------------------------------------------------

**Decision required:** approve the complete category taxonomy and
whether historical expenses may reference inactive categories.

## 6. Expense fields

Dataset: `expenses`

  -----------------------------------------------------------------------------------------------
  Field           Logical     Nullability   Meaning             Validation /          Owner
                  type                                          constraints           
  --------------- ----------- ------------- ------------------- --------------------- -----------
  expense_id      UUID or     Required      Unique internal     Unique; non-empty     Backend
                  String                    expense identifier                        

  merchant_id     UUID or     Required      Merchant that owns  Must reference an     Backend
                  String                    the expense         existing merchant;    
                                                                derive from           
                                                                authenticated session 

  category_id     UUID or     Required      Category assigned   Must reference an     Backend
                  String                    to the expense      approved category     
                                                                under the category    
                                                                lifecycle rules       

  amount          Decimal     Required      Expense amount      Exact decimal;        Backend
                                                                positive value;       
                                                                currency precision    
                                                                and maximum TBD       

  currency_code   String      Required      Currency of the     Must match merchant   Backend
                                            expense amount      currency under MVP    
                                                                policy                

  expense_date    Date        Required      Calendar date to    Valid date;           Merchant /
                                            which the expense   future-date policy    backend
                                            relates             TBD                   

  description     String      Conditional   Merchant-provided   Requiredness and      Merchant
                                            explanation of the  maximum length TBD;   
                                            expense             trim whitespace       

  source_type     Enum        Required      Origin of the       Proposed values:      Backend
                                            expense record      `merchant_entered`,   
                                                                `synthetic_fixture`   

  created_at      Timestamp   Required      Time the expense    Backend-generated     Backend
                                            record was created  timestamp             

  updated_at      Timestamp   Optional      Time the expense    Needed only if        Backend
                                            record was last     editing is approved   
                                            modified                                  
  -----------------------------------------------------------------------------------------------

### 6.1 Expense semantics

-   Expense records represent amounts entered by the merchant or
    inserted as clearly labelled synthetic fixtures.
-   They do not automatically represent every cost incurred by the
    business.
-   An expense total must be labelled as recorded expenses.
-   Expense edit/delete behaviour is not approved by this dictionary and
    must not be implemented by assumption.
-   If edit/delete is later approved, audit-history requirements must be
    considered.

## 7. Dataset manifest fields

Logical object: `dataset_manifest`

  ----------------------------------------------------------------------------------------------------
  Field                 Logical     Nullability   Meaning            Validation /          Owner
                        type                                         constraints           
  --------------------- ----------- ------------- ------------------ --------------------- -----------
  dataset_name          String      Required      Name of the        Non-empty; stable     Data
                                                  logical dataset    naming convention     pipeline

  dataset_version       String      Required      Version of the     Non-empty; versioning Data
                                                  dataset or fixture convention to be      pipeline
                                                                     agreed                

  source_type           Enum        Required      Origin class       Must identify         Data
                                                                     synthetic, authorised pipeline
                                                                     import, or            
                                                                     application-entered   
                                                                     data as applicable    

  created_at            Timestamp   Required      Time the           Valid timestamp       Data
                                                  dataset/manifest                         pipeline
                                                  was created                              

  record_count          Integer     Required      Number of records  Non-negative integer  Data
                                                  represented                              pipeline

  currency              String      Conditional   Currency           Required for monetary Data
                                                  represented by the datasets; follow      pipeline
                                                  dataset            currency policy       

  timezone_assumption   String      Conditional   Timezone           Required when         Data
                                                  assumption used    interpreting local    pipeline
                                                  for source         timestamps            
                                                  timestamps                               

  schema_version        String      Required      Version of the     Must match a          Data
                                                  expected input     supported schema      pipeline
                                                  schema             version               

  notes                 String      Optional      Known limitations, Must not contain      Data
                                                  transformations,   secrets or personal   pipeline
                                                  or exclusions      data                  
  ----------------------------------------------------------------------------------------------------

## 8. Derived metric vocabulary

Derived metrics are calculated outputs, not source fields. Their
definitions must be implemented in backend analytics functions and
documented in the API/analytics contracts.

  -------------------------------------------------------------------------------------------------------
  Metric name                    Logical type      Definition status            Required caution
  ------------------------------ ----------------- ---------------------------- -------------------------
   gross_collections              Decimal           Sum successful incoming     Do not equate
                                                    events in the event period   automatically with
                                                                                 accounting revenue

   refund_total                   Decimal           Sum successful linked       Adjustment event date
                                                    refund events in period      determines period

   reversal_total                 Decimal           Sum successful linked       Adjustment event date
                                                    reversal events in period    determines period

   net_collections                Decimal           gross - refunds - reversals Recorded event math;
                                                                                 not settlement

   successful_transaction_count   Integer           Count successful incoming  Count payment once;
                                                    events by their event date   adjustments do not add
                                                                                 to this count

  recorded_expenses              Decimal           Sum of included              Does not imply all
                                                   merchant-entered/synthetic   business costs are
                                                   expense records for a period captured

  expense_category_total         Decimal           Sum of included expenses for Must reconcile with the
                                                   one category and period      included expense total

   collection_change_amount       Decimal           Current net recorded        Both periods and their
                                                    collections minus prior     dates must be explicit
                                                    period value

  collection_change_percentage   Decimal           Percentage change from a     Undefined for missing or
                                                   valid non-zero baseline      zero baseline

   expense_change_amount          Decimal           Current-period recorded      Must use consistent
                                                    expenses minus prior-period   inclusion rules
                                                    recorded expenses

  expense_change_percentage      Decimal           Percentage change from a     Undefined for missing or
                                                   valid non-zero baseline      zero baseline

  operating_surplus_estimate     Decimal           Approved collection measure  Must be labelled
                                                   minus approved               estimate; not actual
                                                   recorded-expense measure, if profit
                                                   approved                     

  forecast_value                 Decimal           Output of an approved        Must include forecast
                                                   forecasting method, if P1 is period and
                                                   implemented                  uncertainty/limitations
  -------------------------------------------------------------------------------------------------------

### 8.1 Missing, zero, and unavailable

These states are not interchangeable:

-   **Zero:** the metric was calculated and its value is zero under the
    defined inclusion rules.
-   **No records:** no matching source records were found for the query.
-   **Unavailable:** the system cannot calculate the metric because
    required data or a supported method is absent.
-   **Error:** the calculation or request failed.

The API contract must represent these states explicitly enough for the
UI and AI assistant to avoid misleading statements.

## 9. AI request and response vocabulary

Exact JSON structures will be defined in `JSON_SCHEMA_SPECIFICATION.md`.
The following terms define the logical meaning of common AI fields.

  -------------------------------------------------------------------------------
  Field / concept   Logical type      Meaning                   Constraint
  ----------------- ----------------- ------------------------- -----------------
  question          String            Natural-language question Length and
                                      submitted by the merchant content limits to
                                                                be defined in API
                                                                contract

  intent            Enum              Supported analytics       Must map to an
                                      intent identified by      allowlisted
                                      backend                   intent

  tool_name         Enum              Approved backend          Never accept
                                      analytics function        arbitrary
                                      selected for the intent   function names
                                                                from the
                                                                client/model

  tool_result       JSON object       Structured result         Validate against
                                      returned by the approved  the relevant
                                      backend function          result schema

  provenance        JSON object /     Source and calculation    Must identify
                    Enum              context for the result    relevant source
                                                                classes and
                                                                limitations

  answer            String            Natural-language          Must be grounded
                                      explanation shown to the  in validated tool
                                      merchant                  result

  limitation        String or list    Missing-data or           Must not be
                                      interpretation limitation omitted when
                                                                material

  model_id          String            Configured local model    Record for
                                      identifier/version        reproducibility
                                                                and debugging

  prompt_version    String            Version of the            Record with AI
                                      prompt/template used      execution
                                                                metadata

  tool_version      String            Version of the backend    Record with AI
                                      tool                      execution
                                      contract/implementation   metadata
  -------------------------------------------------------------------------------

The model must not be trusted to supply merchant identity, select
unrestricted tools, or calculate financial values.

## 10. Enumerations requiring approval

  -----------------------------------------------------------------------
  Enumeration             Proposed values         Status
  ----------------------- ----------------------- -----------------------
  transaction_status      `SUCCESS`, `FAILED`,    Proposed; approve
                          `PENDING`, `REFUNDED`,  source mapping
                          `REVERSED`, `UNKNOWN`   

  transaction_type        `PAYMENT` and other     Incomplete; do not
                          values only if source   assume
                          supports them           

  source_type             `synthetic_fixture`,    Proposed
  (transaction)           `authorised_import`     

  source_type (expense)   `merchant_entered`,     Proposed
                          `synthetic_fixture`     

  currency_code           `INR` as proposed MVP   Confirm policy
                          default                 

  expense category        Team-approved category  Not yet approved
                          IDs                     

  AI intent               Allowlisted backend     To be specified in AI
                          analytics intents       tool definitions
  -----------------------------------------------------------------------

Unknown values must be rejected, quarantined, or explicitly represented
as unknown according to the relevant import rule. Do not coerce unknown
values into a valid category or status.

## 11. Field ownership and trust boundaries

  ------------------------------------------------------------------------
  Field group             Authoritative owner      Trust rule
  ----------------------- ------------------------ -----------------------
  merchant identity       Backend                  Never trust
                          session/authentication   client-supplied
                          layer                    merchant ID

  imported transaction    Approved source +        Preserve source
  values                  validated ingestion      provenance; do not
                          pipeline                 invent missing values

  expense input           Merchant input,          Client validation is
                          validated by backend     not sufficient

  category reference data Approved product/backend Client cannot create
                          configuration            arbitrary categories
                                                   unless explicitly
                                                   supported

  derived metrics         Backend analytics layer  LLM and browser are not
                                                   authoritative
                                                   calculators

  AI explanation          LLM constrained by       Validate output; do not
                          backend result           trust unsupported
                                                   claims

  dataset manifest        Data pipeline            Must describe actual
                                                   source and
                                                   transformations
  ------------------------------------------------------------------------

## 12. Open decisions

  -------------------------------------------------------------------------
  ID                      Decision                  Impact
  ----------------------- ------------------------- -----------------------
  DI-001                  Confirm actual source     Transaction mapping
                          dataset fields and source 
                          licence/authorisation     

   DI-002                  Canonical status rules    Resolved by MI-D001;
                           approved; real-source     source mapping remains
                           mapping remains open      source-dependent

   DI-003                  Linked adjustments and    Resolved by MI-D001:
                           nonnegative amount signs  event-date attribution
                           approved                  and nonnegative values

   DI-004                  P0 INR and two-place      Resolved by MI-D001;
                           precision approved       other currencies require
                                                     separate approval

   DI-005                  Asia/Kolkata and half-open Resolved by MI-D002;
                           reporting boundaries     source timestamp mapping
                           approved                  remains source-dependent

  DI-006                  Approve expense category  Expense entry and
                          IDs and labels            breakdown

  DI-007                  Decide whether expense    Expense form validation
                          description is required   

  DI-008                  Decide future-date and    Expense form validation
                          maximum-amount validation 

  DI-009                  Decide expense            Data lifecycle
                          edit/delete support and   
                          audit requirements        

  DI-010                  Approve operating surplus Dashboard and AI
                          estimate formula and      
                          exclusions                

  DI-011                  Confirm whether stable    Repeat-customer P1
                          customer identifiers are  
                          available and permitted   

  DI-012                  Approve the               UI and AI behaviour
                          representation of zero,   
                          no records, unavailable,  
                          and error in API          
                          contracts                 

  DI-013                  Confirm whether           Import deduplication
                          `source_transaction_id`   
                          may be retained and how   
                          duplicates are identified 
  -------------------------------------------------------------------------

## 13. Definition of done

-   [ ] Logical fields for merchants, transactions, expense categories,
    expenses, and dataset manifests are reviewed.
-   [ ] Requiredness and validation rules are agreed.
-   [ ] Transaction status and amount sign conventions are approved.
-   [ ] Currency precision and timezone conventions are approved.
-   [ ] Expense category taxonomy is approved.
-   [ ] Derived metric definitions are aligned with the PRD.
-   [ ] Missing, zero, unavailable, and error states are represented in
    the future API contracts.
-   [ ] Field ownership and trust boundaries are understood by frontend,
    backend, and AI implementation work.
-   [ ] Every source-specific field is mapped against the actual
    approved dataset before import implementation.

## 14. Mandatory instruction for AI-assisted development

When creating code, schemas, database models, import scripts, or prompts
from this dictionary:

1.  Use the definitions and logical types specified here.
2.  Do not assume a logical field is present in an external dataset
    until verified.
3.  Do not silently rename, reinterpret, or coerce fields.
4.  Do not use floating-point arithmetic for money.
5.  Do not treat null, zero, no records, unavailable, and error as
    equivalent.
6.  Do not invent enum values or map unknown values without an approved
    rule.
7.  Do not trust client-supplied merchant identity.
8.  Keep source fields, merchant-entered fields, and derived metrics
    distinct.
9.  Treat open decisions as unresolved until approved.
10. If an implementation requires a field or rule not defined here,
    report the gap and request a decision instead of guessing.

------------------------------------------------------------------------

**Document end --- MI-DICT-005**
