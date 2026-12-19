import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ExpensesPage } from "../src/features/expenses/ExpensesPage";
import { TransactionsPage } from "../src/features/transactions/TransactionsPage";
import { merchantDataApi } from "../src/services/merchant-data-api";

const category = {
  category_id: "category-rent",
  category_key: "RENT",
  name: "Rent",
  is_active: true,
  display_order: 10,
};

const transaction = {
  transaction_id: "transaction-1",
  occurred_at: "2026-01-10T07:00:00Z",
  amount: "1500.00",
  currency: "INR",
  status: "SUCCESS" as const,
  transaction_type: "INCOMING" as const,
  payment_method: "UPI",
  original_transaction_id: null,
  provenance: "synthetic_fixture" as const,
};

const expense = {
  expense_id: "expense-1",
  amount: "250.00",
  currency: "INR",
  category_id: category.category_id,
  category_name: "Rent",
  description: "Shop rent",
  expense_date: "2026-01-15",
  provenance: "merchant_entered" as const,
  created_at: "2026-01-15T08:00:00Z",
};

const pagination = { limit: 25, offset: 0, total: 1, has_more: false };

beforeEach(() => {
  vi.spyOn(merchantDataApi, "listTransactions").mockResolvedValue({
    items: [transaction],
    pagination,
    availability: "available",
  });
  vi.spyOn(merchantDataApi, "getTransaction").mockResolvedValue(transaction);
  vi.spyOn(merchantDataApi, "listExpenses").mockResolvedValue({
    items: [expense],
    pagination,
    availability: "available",
  });
  vi.spyOn(merchantDataApi, "listExpenseCategories").mockResolvedValue({
    items: [category],
  });
  vi.spyOn(merchantDataApi, "createExpense").mockResolvedValue(expense);
});

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("transactions feature components", () => {
  it("shows only API records and opens API-backed transaction details", async () => {
    render(<TransactionsPage timezone="Asia/Kolkata" />);
    expect(await screen.findByText("Incoming payment")).toBeInTheDocument();
    expect(screen.getByText("₹1,500.00")).toBeInTheDocument();
    expect(screen.getByText("Synthetic demo data")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "View details" }));
    expect(await screen.findByRole("dialog")).toBeInTheDocument();
    expect(await screen.findByText("Payment method")).toBeInTheDocument();
    expect(screen.getByText("UPI")).toBeInTheDocument();
  });

  it("applies date and status filters using backend pagination", async () => {
    const list = vi.mocked(merchantDataApi.listTransactions);
    render(<TransactionsPage timezone="Asia/Kolkata" />);
    await screen.findByText("Incoming payment");
    fireEvent.change(screen.getByLabelText("Filter start date"), {
      target: { value: "2026-01-01" },
    });
    fireEvent.change(screen.getByLabelText("Filter end date"), {
      target: { value: "2026-01-31" },
    });
    fireEvent.change(screen.getByLabelText("Filter transaction status"), {
      target: { value: "SUCCESS" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Apply filters" }));

    await waitFor(() =>
      expect(list).toHaveBeenLastCalledWith(
        { start_date: "2026-01-01", end_date: "2026-01-31" },
        "SUCCESS",
        25,
        0,
      ),
    );
  });

  it("loads the next transaction page using the accumulated offset", async () => {
    const firstPage = Array.from({ length: 25 }, (_, index) => ({
      ...transaction,
      transaction_id: `transaction-${index}`,
    }));
    const list = vi.mocked(merchantDataApi.listTransactions);
    list
      .mockResolvedValueOnce({
        items: firstPage,
        pagination: { limit: 25, offset: 0, total: 26, has_more: true },
        availability: "available",
      })
      .mockResolvedValueOnce({
        items: [{ ...transaction, transaction_id: "transaction-26" }],
        pagination: { limit: 25, offset: 25, total: 26, has_more: false },
        availability: "available",
      });
    render(<TransactionsPage timezone="Asia/Kolkata" />);
    await screen.findByRole("button", { name: "Load more" });
    fireEvent.click(screen.getByRole("button", { name: "Load more" }));
    await waitFor(() => expect(list).toHaveBeenLastCalledWith({}, "", 25, 25));
    expect(await screen.findByText("Showing 1–26 of 26")).toBeInTheDocument();
  });

  it("distinguishes an empty transaction result from an API failure", async () => {
    vi.mocked(merchantDataApi.listTransactions).mockResolvedValueOnce({
      items: [],
      pagination: { limit: 25, offset: 0, total: 0, has_more: false },
      availability: "no_records",
    });
    const view = render(<TransactionsPage timezone="Asia/Kolkata" />);
    expect(
      await screen.findByText("No transactions found"),
    ).toBeInTheDocument();
    view.unmount();

    vi.mocked(merchantDataApi.listTransactions).mockRejectedValueOnce(
      new Error("The transaction service is unavailable."),
    );
    render(<TransactionsPage timezone="Asia/Kolkata" />);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "transaction service is unavailable",
    );
  });
});

describe("expense feature components", () => {
  it("validates amount and category before making a write", async () => {
    render(<ExpensesPage currency="INR" csrfToken="csrf-test" />);
    await screen.findByText(/Shop rent/);
    fireEvent.change(screen.getByLabelText("Expense amount in INR"), {
      target: { value: "0.00" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Save expense" }));

    expect(
      await screen.findByText(
        /positive amount with exactly two decimal places/i,
      ),
    ).toBeInTheDocument();
    expect(merchantDataApi.createExpense).not.toHaveBeenCalled();
  });

  it("prevents duplicate submits and refreshes the list after confirmation", async () => {
    let finishSave: ((value: typeof expense) => void) | undefined;
    vi.mocked(merchantDataApi.createExpense).mockImplementation(
      () =>
        new Promise((resolve) => {
          finishSave = resolve;
        }),
    );
    render(<ExpensesPage currency="INR" csrfToken="csrf-test" />);
    await screen.findByText(/Shop rent/);
    fireEvent.change(screen.getByLabelText("Expense amount in INR"), {
      target: { value: "42.50" },
    });
    fireEvent.change(screen.getByLabelText("Expense category"), {
      target: { value: category.category_id },
    });
    const submit = screen.getByRole("button", { name: "Save expense" });
    fireEvent.click(submit);
    fireEvent.click(submit);
    expect(merchantDataApi.createExpense).toHaveBeenCalledTimes(1);
    expect(submit).toBeDisabled();

    finishSave?.({ ...expense, amount: "42.50" });
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Expense saved",
    );
    await waitFor(() =>
      expect(merchantDataApi.listExpenses).toHaveBeenCalledTimes(2),
    );
    expect(merchantDataApi.createExpense).toHaveBeenCalledWith(
      expect.objectContaining({
        amount: "42.50",
        currency: "INR",
        category_id: category.category_id,
      }),
      expect.any(String),
      "csrf-test",
    );
  });

  it("shows save errors and retains entered values", async () => {
    vi.mocked(merchantDataApi.createExpense).mockRejectedValueOnce(
      new Error("The expense service is temporarily unavailable."),
    );
    render(<ExpensesPage currency="INR" csrfToken="csrf-test" />);
    await screen.findByText(/Shop rent/);
    fireEvent.change(screen.getByLabelText("Expense amount in INR"), {
      target: { value: "42.50" },
    });
    fireEvent.change(screen.getByLabelText("Expense category"), {
      target: { value: category.category_id },
    });
    fireEvent.click(screen.getByRole("button", { name: "Save expense" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "temporarily unavailable",
    );
    expect(screen.getByLabelText("Expense amount in INR")).toHaveValue("42.50");
    expect(screen.getByLabelText("Expense category")).toHaveValue(
      category.category_id,
    );
  });

  it("shows an empty expense history without inventing rows", async () => {
    vi.mocked(merchantDataApi.listExpenses).mockResolvedValueOnce({
      items: [],
      pagination: { limit: 25, offset: 0, total: 0, has_more: false },
      availability: "no_records",
    });
    render(<ExpensesPage currency="INR" csrfToken="csrf-test" />);
    expect(await screen.findByText("No recorded expenses")).toBeInTheDocument();
    expect(screen.queryByRole("article")).not.toBeInTheDocument();
  });
});
