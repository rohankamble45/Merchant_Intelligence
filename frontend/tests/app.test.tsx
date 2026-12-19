import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { readFileSync } from "node:fs";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../src/app/App";

const merchant = {
  merchant_id: "00000000-0000-4000-8000-000000000001",
  display_name: "Synthetic Chai Corner",
  currency: "INR",
  timezone: "Asia/Kolkata",
};

function summary(
  start = "2026-01-01",
  end = "2026-01-31",
  zero = false,
  empty = false,
) {
  return {
    period: {
      start_date: start,
      end_date: end,
      timezone: "Asia/Kolkata",
      start_at: `${start}T00:00:00Z`,
      end_at: `${end}T00:00:00Z`,
      boundary: "start_inclusive_end_exclusive" as const,
      duration_days: 31,
    },
    currency: "INR",
    collections: {
      gross_collections: zero ? "0.00" : "4200.00",
      refund_total: zero ? "0.00" : "300.00",
      reversal_total: "0.00",
      net_collections: zero ? "0.00" : "3900.00",
      successful_transaction_count: zero ? 0 : 4,
      failed_transaction_count: 1,
      pending_transaction_count: 0,
      availability: empty ? ("no_records" as const) : ("available" as const),
      provenance: empty
        ? []
        : ([
            "payment_transaction",
            "synthetic_fixture",
            "backend_derived",
          ] as const),
    },
    recorded_expenses: {
      total: zero ? "0.00" : "700.00",
      expense_count: zero ? 0 : 2,
      availability: empty ? ("no_records" as const) : ("available" as const),
      provenance: empty
        ? []
        : (["synthetic_fixture", "backend_derived"] as const),
    },
  };
}

function breakdown(start = "2026-01-01", end = "2026-01-31", empty = false) {
  return {
    period: {
      start_date: start,
      end_date: end,
      timezone: "Asia/Kolkata",
      start_at: `${start}T00:00:00Z`,
      end_at: `${end}T00:00:00Z`,
      boundary: "start_inclusive_end_exclusive" as const,
      duration_days: 31,
    },
    currency: "INR",
    availability: empty ? ("no_records" as const) : ("available" as const),
    provenance: empty
      ? []
      : (["synthetic_fixture", "backend_derived"] as const),
    excluded_record_count: 0,
    recorded_expense_total: empty ? "0.00" : "700.00",
    expense_count: empty ? 0 : 2,
    categories: empty
      ? []
      : [
          {
            category_id: "00000000-0000-4000-8000-000000002012",
            category_key: "RENT",
            category_name: "Rent",
            display_order: 10,
            amount: "500.00",
            expense_count: 1,
          },
          {
            category_id: "00000000-0000-4000-8000-000000002011",
            category_key: "SUPPLIES",
            category_name: "Supplies",
            display_order: 20,
            amount: "200.00",
            expense_count: 1,
          },
        ],
  };
}

function envelope<T>(data: T) {
  return {
    contract_version: "0.1",
    request_id: "request-1",
    status: "success",
    data,
    error: null,
    meta: { generated_at: "2026-12-19T00:00:00Z" },
  };
}

function response(status: number, body: unknown): Response {
  return {
    status,
    ok: status >= 200 && status < 300,
    json: async () => body,
  } as Response;
}

function successfulFetch(options?: { empty?: boolean; zero?: boolean }) {
  return vi.fn(async (input: RequestInfo | URL) => {
    const url = new URL(String(input));
    if (url.pathname.endsWith("/me"))
      return response(200, envelope({ merchant }));
    if (url.pathname.endsWith("/demo/session"))
      return response(
        201,
        envelope({
          merchant,
          csrf_token: "csrf",
          expires_at: "2026-12-19T00:30:00Z",
        }),
      );
    const start = url.searchParams.get("start_date") ?? "2026-01-01";
    const end = url.searchParams.get("end_date") ?? "2026-01-31";
    if (url.pathname.endsWith("/dashboard/summary"))
      return response(
        200,
        envelope(summary(start, end, options?.zero, options?.empty)),
      );
    if (url.pathname.endsWith("/analytics/expense-breakdown"))
      return response(200, envelope(breakdown(start, end, options?.empty)));
    return response(404, {});
  });
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("dashboard", () => {
  it("shows a loading state before the merchant session resolves", () => {
    const fetchMock = vi.fn(() => new Promise<Response>(() => undefined));
    vi.stubGlobal("fetch", fetchMock);
    const view = render(<App />);
    expect(screen.getByLabelText("Loading dashboard")).toHaveAttribute(
      "aria-busy",
      "true",
    );
    view.unmount();
  });

  it("bootstraps demo access and renders backend collections, expenses, and provenance", async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = new URL(String(input));
      if (url.pathname.endsWith("/me"))
        return response(200, envelope({ merchant }));
      return successfulFetch()(input);
    });
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);

    expect(
      await screen.findByRole("heading", { name: "Your business at a glance" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Synthetic Chai Corner")).toBeInTheDocument();
    expect(screen.getByText("₹4,200.00")).toBeInTheDocument();
    expect(screen.getByText("₹3,900.00")).toBeInTheDocument();
    expect(screen.getByText("₹700.00")).toBeInTheDocument();
    expect(screen.getByText("Rent")).toBeInTheDocument();
    expect(screen.getAllByText("Synthetic demo data").length).toBeGreaterThan(
      0,
    );
    expect(
      screen.getByText(
        /do not represent all income, costs, profit, or available cash/i,
      ),
    ).toBeInTheDocument();

    const sessionCall = fetchMock.mock.calls.find(([input]) =>
      String(input).includes("/demo/session"),
    );
    expect(sessionCall).toBeDefined();
    expect(sessionCall?.[1]?.credentials).toBe("include");
    expect(JSON.parse(String(sessionCall?.[1]?.body))).toEqual({
      merchant_id: merchant.merchant_id,
    });
  });

  it("distinguishes no records from an available zero amount", async () => {
    vi.stubGlobal("fetch", successfulFetch({ empty: true, zero: true }));
    const emptyView = render(<App />);
    expect(
      await screen.findAllByText("No records were found for this period."),
    ).toHaveLength(3);
    expect(
      screen.getByText("No expense records are available for this period."),
    ).toBeInTheDocument();
    emptyView.unmount();
    vi.stubGlobal("fetch", successfulFetch({ zero: true }));
    render(<App />);
    expect(await screen.findAllByText("₹0.00")).not.toHaveLength(0);
  });

  it("shows API failures and allows retry", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        response(503, {
          status: "error",
          error: {
            code: "DEPENDENCY_UNAVAILABLE",
            message: "The data service is temporarily unavailable.",
            details: [],
            retryable: true,
          },
        }),
      )
      .mockImplementation(successfulFetch());
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "data service is temporarily unavailable",
    );
    fireEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(
      await screen.findByRole("heading", { name: "Your business at a glance" }),
    ).toBeInTheDocument();
  });

  it("applies a selected date range to all dashboard requests", async () => {
    const fetchMock = successfulFetch();
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);
    await screen.findByRole("heading", { name: "Your business at a glance" });
    fireEvent.change(screen.getByLabelText("Start date"), {
      target: { value: "2026-02-01" },
    });
    fireEvent.change(screen.getByLabelText("End date"), {
      target: { value: "2026-02-28" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Apply dates" }));

    await waitFor(() => {
      const filteredCalls = fetchMock.mock.calls.filter(([input]) =>
        String(input).includes("start_date=2026-02-01"),
      );
      expect(filteredCalls).toHaveLength(2);
    });
    expect(
      await screen.findByText("1 Feb 2026 – 28 Feb 2026"),
    ).toBeInTheDocument();
  });

  it("keeps navigation and summary content usable at narrow viewports", async () => {
    Object.defineProperty(window, "innerWidth", {
      configurable: true,
      value: 360,
    });
    vi.stubGlobal("fetch", successfulFetch());
    render(<App />);
    expect(
      await screen.findByRole("navigation", { name: "Main navigation" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Overview" })).toHaveAttribute(
      "aria-current",
      "page",
    );
    expect(
      await screen.findByRole("heading", { name: "Collections" }),
    ).toBeInTheDocument();
    const styles = readFileSync("src/app/styles.css", "utf8");
    expect(styles).toContain("@media (max-width: 700px)");
    expect(styles).toContain("@media (max-width: 380px)");
  });
});

describe("management screens integration", () => {
  it("uses the backend list, detail, category, and idempotent expense endpoints", async () => {
    const apiTransaction = {
      transaction_id: "10000000-0000-4000-8000-000000000001",
      occurred_at: "2026-01-10T07:00:00Z",
      amount: "1500.00",
      currency: "INR",
      status: "SUCCESS",
      transaction_type: "INCOMING",
      payment_method: "UPI",
      original_transaction_id: null,
      provenance: "synthetic_fixture",
    };
    const apiExpense = {
      expense_id: "30000000-0000-4000-8000-000000000001",
      amount: "42.50",
      currency: "INR",
      category_id: "00000000-0000-4000-8000-000000002012",
      category_name: "Rent",
      description: "Shop rent",
      expense_date: "2026-01-15",
      provenance: "merchant_entered",
      created_at: "2026-01-15T08:00:00Z",
    };
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = new URL(String(input));
        if (url.pathname === "/api/v1/transactions")
          return response(
            200,
            envelope({
              items: [apiTransaction],
              pagination: { limit: 25, offset: 0, total: 1, has_more: false },
              availability: "available",
            }),
          );
        if (url.pathname.endsWith(apiTransaction.transaction_id))
          return response(200, envelope(apiTransaction));
        if (url.pathname === "/api/v1/expenses/categories")
          return response(
            200,
            envelope({
              items: [
                {
                  category_id: apiExpense.category_id,
                  category_key: "RENT",
                  name: "Rent",
                  is_active: true,
                  display_order: 10,
                },
              ],
            }),
          );
        if (url.pathname === "/api/v1/expenses" && init?.method === "POST")
          return response(201, envelope(apiExpense));
        if (url.pathname === "/api/v1/expenses")
          return response(
            200,
            envelope({
              items: [apiExpense],
              pagination: { limit: 25, offset: 0, total: 1, has_more: false },
              availability: "available",
            }),
          );
        return successfulFetch()(input);
      },
    );
    vi.stubGlobal("fetch", fetchMock);
    render(<App />);
    await screen.findByRole("heading", { name: "Your business at a glance" });

    fireEvent.click(screen.getByRole("button", { name: "Transactions" }));
    expect(await screen.findByText("Incoming payment")).toBeInTheDocument();
    expect(screen.getByText("₹1,500.00")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "View details" }));
    expect(await screen.findByRole("dialog")).toBeInTheDocument();
    fireEvent.click(
      screen.getByRole("button", { name: "Close transaction details" }),
    );

    fireEvent.click(screen.getByRole("button", { name: "Expenses" }));
    await screen.findByText(/Shop rent/);
    fireEvent.change(screen.getByLabelText("Expense amount in INR"), {
      target: { value: "42.50" },
    });
    fireEvent.change(screen.getByLabelText("Expense category"), {
      target: { value: apiExpense.category_id },
    });
    fireEvent.click(screen.getByRole("button", { name: "Save expense" }));
    expect(await screen.findByRole("status")).toHaveTextContent(
      "Expense saved",
    );

    const createCall = fetchMock.mock.calls.find(
      ([input, init]) =>
        new URL(String(input)).pathname === "/api/v1/expenses" &&
        init?.method === "POST",
    );
    expect(createCall).toBeDefined();
    const headers = new Headers(createCall?.[1]?.headers);
    expect(headers.get("X-CSRF-Token")).toBe("csrf");
    expect(headers.get("Idempotency-Key")).toBeTruthy();
    expect(createCall?.[1]?.credentials).toBe("include");
    const payload = JSON.parse(String(createCall?.[1]?.body)) as Record<
      string,
      unknown
    >;
    expect(payload).toMatchObject({
      amount: "42.50",
      currency: "INR",
      category_id: apiExpense.category_id,
    });
    expect(payload).not.toHaveProperty("merchant_id");
    expect(payload).toHaveProperty("expense_date");
  });
});
