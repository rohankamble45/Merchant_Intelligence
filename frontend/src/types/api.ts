export type Availability =
  "available" | "no_records" | "partial" | "unavailable";

export type Provenance =
  | "payment_transaction"
  | "merchant_entered"
  | "synthetic_fixture"
  | "backend_derived";

export interface ApiError {
  code: string;
  message: string;
  details: { field: string; issue: string }[];
  retryable: boolean;
}

export interface ApiEnvelope<T> {
  contract_version: "0.1";
  request_id: string;
  status: "success" | "error";
  data: T | null;
  error: ApiError | null;
  meta: { generated_at: string };
}

export interface Merchant {
  merchant_id: string;
  display_name: string;
  currency: string;
  timezone: string;
}

export interface ResolvedPeriod {
  start_date: string;
  end_date: string;
  timezone: string;
  start_at: string;
  end_at: string;
  boundary: "start_inclusive_end_exclusive";
  duration_days: number;
}

export interface DashboardPeriod {
  start_date: string;
  end_date: string;
}

export interface CollectionSummary {
  gross_collections: string;
  refund_total: string;
  reversal_total: string;
  net_collections: string;
  successful_transaction_count: number;
  failed_transaction_count: number;
  pending_transaction_count: number;
  availability: Availability;
  provenance: Provenance[];
}

export interface RecordedExpenseSummary {
  total: string;
  expense_count: number;
  availability: Availability;
  provenance: Provenance[];
}

export interface DashboardSummary {
  period: ResolvedPeriod;
  currency: string;
  collections: CollectionSummary;
  recorded_expenses: RecordedExpenseSummary;
}

export interface ExpenseCategoryTotal {
  category_id: string;
  category_key: string;
  category_name: string;
  display_order: number;
  amount: string;
  expense_count: number;
}

export interface ExpenseBreakdown {
  period: ResolvedPeriod;
  currency: string;
  availability: Availability;
  provenance: Provenance[];
  excluded_record_count: number;
  recorded_expense_total: string;
  expense_count: number;
  categories: ExpenseCategoryTotal[];
}

export type ComparisonMetric =
  "collections" | "recorded_expenses" | "successful_transaction_count";

export interface ComparisonValue {
  value: string | number;
  availability: Availability;
  provenance: Provenance[];
}

export interface PeriodComparison {
  metric: ComparisonMetric;
  currency: string | null;
  periods: { current: ResolvedPeriod; comparison: ResolvedPeriod };
  current: ComparisonValue;
  comparison: ComparisonValue;
  absolute_change: string | number | null;
  percentage_change: string | null;
  percentage_change_reason: string | null;
}

export interface DemoSession {
  merchant: Merchant;
  csrf_token: string;
  expires_at: string;
}

export interface DashboardData {
  summary: DashboardSummary;
  breakdown: ExpenseBreakdown;
}

export type TransactionStatus =
  | "SUCCESS"
  | "FAILED"
  | "PENDING"
  | "REFUNDED"
  | "PARTIALLY_REFUNDED"
  | "REVERSED"
  | "UNKNOWN";

export type TransactionType = "INCOMING" | "REFUND" | "REVERSAL";

export interface Transaction {
  transaction_id: string;
  occurred_at: string;
  amount: string;
  currency: string;
  status: TransactionStatus;
  transaction_type: TransactionType | null;
  payment_method: string | null;
  original_transaction_id: string | null;
  provenance: "payment_transaction" | "synthetic_fixture";
}

export interface Pagination {
  limit: number;
  offset: number;
  total: number;
  has_more: boolean;
}

export interface TransactionList {
  items: Transaction[];
  pagination: Pagination;
  availability: Availability;
}

export interface ImportSummary {
  accepted: number;
  rejected: number;
  duplicates: number;
  rejected_rows: { row: number; reason: string }[];
}

export interface Expense {
  expense_id: string;
  amount: string;
  currency: string;
  category_id: string;
  category_name: string;
  description: string | null;
  expense_date: string;
  provenance: "merchant_entered" | "synthetic_fixture";
  created_at: string;
}

export interface ExpenseList {
  items: Expense[];
  pagination: Pagination;
  availability: Availability;
}

export interface ExpenseCategory {
  category_id: string;
  category_key: string;
  name: string;
  is_active: boolean;
  display_order: number;
}

export interface ExpenseCategories {
  items: ExpenseCategory[];
}

export interface CreateExpenseInput {
  amount: string;
  currency: "INR";
  category_id: string;
  expense_date: string;
  description?: string;
}
