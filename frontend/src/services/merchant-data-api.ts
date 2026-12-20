import { apiRequest } from "./api-client";
import type {
  CreateExpenseInput,
  Expense,
  ExpenseCategories,
  ImportSummary,
  ExpenseList,
  Transaction,
  TransactionList,
  TransactionStatus,
} from "../types/api";

export interface ListFilters {
  start_date?: string;
  end_date?: string;
}

function listParams(
  filters: ListFilters,
  limit: number,
  offset: number,
  extra: Record<string, string | undefined> = {},
): string {
  const params = new URLSearchParams({
    limit: String(limit),
    offset: String(offset),
  });
  if (filters.start_date && filters.end_date) {
    params.set("start_date", filters.start_date);
    params.set("end_date", filters.end_date);
  }
  for (const [key, value] of Object.entries(extra)) {
    if (value) params.set(key, value);
  }
  return `?${params.toString()}`;
}

export const merchantDataApi = {
  importTransactions(file: File, csrfToken: string): Promise<ImportSummary> {
    const body = new FormData();
    body.append("file", file);
    return apiRequest("/api/v1/transactions/import", {
      method: "POST",
      headers: { "X-CSRF-Token": csrfToken },
      body,
    });
  },
  listTransactions(
    filters: ListFilters,
    status: TransactionStatus | "",
    limit: number,
    offset: number,
  ): Promise<TransactionList> {
    const query = listParams(filters, limit, offset, {
      status: status || undefined,
      sort: "occurred_at:desc",
    });
    return apiRequest(`/api/v1/transactions${query}`);
  },

  getTransaction(transactionId: string): Promise<Transaction> {
    return apiRequest(
      `/api/v1/transactions/${encodeURIComponent(transactionId)}`,
    );
  },

  listExpenses(
    filters: ListFilters,
    limit: number,
    offset: number,
  ): Promise<ExpenseList> {
    const query = listParams(filters, limit, offset, {
      sort: "expense_date:desc",
    });
    return apiRequest(`/api/v1/expenses${query}`);
  },

  listExpenseCategories(): Promise<ExpenseCategories> {
    return apiRequest("/api/v1/expenses/categories");
  },

  createExpense(
    input: CreateExpenseInput,
    idempotencyKey: string,
    csrfToken: string,
  ): Promise<Expense> {
    return apiRequest("/api/v1/expenses", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Idempotency-Key": idempotencyKey,
        "X-CSRF-Token": csrfToken,
      },
      body: JSON.stringify(input),
    });
  },
};
