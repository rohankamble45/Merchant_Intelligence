import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { InsightsPage } from "../src/features/analytics/InsightsPage";
import { periodForGranularity } from "../src/features/analytics/period-presets";

const period = {
  start_date: "2026-03-01",
  end_date: "2026-03-19",
  timezone: "Asia/Kolkata",
  start_at: "2026-02-28T18:30:00Z",
  end_at: "2026-03-19T18:30:00Z",
  boundary: "start_inclusive_end_exclusive" as const,
  duration_days: 19,
};
const previous = {
  ...period,
  start_date: "2026-02-01",
  end_date: "2026-02-19",
  start_at: "2026-01-31T18:30:00Z",
  end_at: "2026-02-19T18:30:00Z",
};

function breakdown(
  availability: "available" | "no_records" | "unavailable" = "available",
) {
  return {
    period,
    currency: "INR",
    availability,
    provenance:
      availability === "unavailable"
        ? []
        : ["merchant_entered", "backend_derived"],
    excluded_record_count: 0,
    recorded_expense_total: availability === "available" ? "1250.00" : "0.00",
    expense_count: availability === "available" ? 2 : 0,
    categories:
      availability === "available"
        ? [
            {
              category_id: "c1",
              category_key: "RENT",
              category_name: "Rent",
              display_order: 1,
              amount: "1000.00",
              expense_count: 1,
            },
            {
              category_id: "c2",
              category_key: "SUPPLIES",
              category_name: "Supplies",
              display_order: 2,
              amount: "250.00",
              expense_count: 1,
            },
          ]
        : [],
  };
}

function comparison(
  metric: "collections" | "recorded_expenses" | "successful_transaction_count",
  currentValue: string | number = metric === "successful_transaction_count"
    ? 4
    : "900.00",
  previousValue: string | number = metric === "successful_transaction_count"
    ? 2
    : "1200.00",
  percentage: string | null = "-25.00",
  reason: string | null = null,
) {
  return {
    metric,
    currency: metric === "successful_transaction_count" ? null : "INR",
    periods: { current: period, comparison: previous },
    current: {
      value: currentValue,
      availability: "available" as const,
      provenance: ["backend_derived"],
    },
    comparison: {
      value: previousValue,
      availability: "available" as const,
      provenance: ["payment_transaction"],
    },
    absolute_change: metric === "successful_transaction_count" ? 2 : "-300.00",
    percentage_change:
      metric === "successful_transaction_count" ? "100.00" : percentage,
    percentage_change_reason: reason,
  };
}

function envelope<T>(data: T) {
  return {
    contract_version: "0.1",
    request_id: "test-1",
    status: "success",
    data,
    error: null,
    meta: { generated_at: "2026-03-19T00:00:00Z" },
  };
}

function fetchFor(
  options: {
    empty?: boolean;
    zero?: boolean;
    unavailable?: boolean;
    fail?: boolean;
  } = {},
) {
  return vi.fn(async (input: RequestInfo | URL) => {
    const url = new URL(String(input));
    if (options.fail) {
      return {
        status: 503,
        ok: false,
        json: async () => ({
          status: "error",
          error: {
            code: "DEPENDENCY_UNAVAILABLE",
            message: "Analytics is temporarily unavailable.",
            details: [],
            retryable: true,
          },
        }),
      } as Response;
    }
    let data: unknown;
    if (url.pathname.endsWith("/expense-breakdown"))
      data = breakdown(
        options.unavailable
          ? "unavailable"
          : options.empty
            ? "no_records"
            : "available",
      );
    else {
      const metric = url.searchParams.get("metric") as
        "collections" | "recorded_expenses" | "successful_transaction_count";
      data = comparison(
        metric,
        metric === "recorded_expenses" && options.empty ? "0.00" : undefined,
        metric === "recorded_expenses" && options.empty ? "0.00" : undefined,
        metric === "recorded_expenses" && options.empty ? null : undefined,
        metric === "recorded_expenses" && options.empty
          ? "zero_comparison_baseline"
          : null,
      );
      if (options.zero && metric === "recorded_expenses") {
        const current = (data as ReturnType<typeof comparison>).current;
        const comparisonPeriodValue = (data as ReturnType<typeof comparison>)
          .comparison;
        data = {
          ...data,
          current: { ...current, value: "0.00" },
          comparison: { ...comparisonPeriodValue, value: "0.00" },
          absolute_change: "0.00",
          percentage_change: null,
          percentage_change_reason: "zero_comparison_baseline",
        };
      }
      if (options.unavailable) {
        const result = data as ReturnType<typeof comparison>;
        data = {
          ...result,
          current: { ...result.current, availability: "unavailable" },
          comparison: { ...result.comparison, availability: "unavailable" },
          absolute_change: null,
          percentage_change: null,
          percentage_change_reason: "data_unavailable",
        };
      }
    }
    return {
      status: 200,
      ok: true,
      json: async () => envelope(data),
    } as Response;
  });
}

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

describe("analytics insights", () => {
  it("resolves daily, Monday-start weekly, and monthly date windows", () => {
    const reference = new Date("2026-03-18T12:00:00Z");
    expect(periodForGranularity("daily", reference)).toEqual({
      start_date: "2026-03-18",
      end_date: "2026-03-18",
    });
    expect(periodForGranularity("weekly", reference)).toEqual({
      start_date: "2026-03-16",
      end_date: "2026-03-18",
    });
    expect(periodForGranularity("monthly", reference)).toEqual({
      start_date: "2026-03-01",
      end_date: "2026-03-18",
    });
    expect(
      periodForGranularity("weekly", new Date("2026-03-22T18:00:00Z")),
    ).toEqual({ start_date: "2026-03-16", end_date: "2026-03-22" });
  });

  it("requests backend aggregates, shows exact values and handles negative changes and zero baseline", async () => {
    const selectedMonth = periodForGranularity("monthly");
    const request = fetchFor();
    vi.stubGlobal("fetch", request);
    render(<InsightsPage />);

    expect(
      await screen.findByRole("heading", { name: "Activity summary" }),
    ).toBeInTheDocument();
    const negativeChanges = document.querySelectorAll(
      ".comparison-card .change-negative",
    );
    expect(negativeChanges).toHaveLength(2);
    expect(negativeChanges[0]).toHaveTextContent("-₹300.00 · -25.00%");
    expect(screen.getByText("₹1,000.00")).toBeInTheDocument();
    expect(screen.getByText("₹250.00")).toBeInTheDocument();
    const urls = request.mock.calls.map(([input]) => new URL(String(input)));
    expect(
      urls.filter((url) => url.pathname.endsWith("/analytics/compare")),
    ).toHaveLength(3);
    expect(
      urls
        .filter((url) => url.pathname.endsWith("/analytics/compare"))
        .every(
          (url) =>
            url.searchParams.get("current_start_date") ===
            selectedMonth.start_date,
        ),
    ).toBe(true);

    const zeroRequest = fetchFor({ empty: true });
    vi.stubGlobal("fetch", zeroRequest);
    fireEvent.click(screen.getByRole("button", { name: "Daily" }));
    await waitFor(() => expect(zeroRequest).toHaveBeenCalled());
    await waitFor(() =>
      expect(
        document.querySelector(
          ".comparison-card:nth-child(2) .change-negative",
        ),
      ).toHaveTextContent(
        "Percentage change unavailable because the comparison period was zero.",
      ),
    );
  });

  it("distinguishes no records and unavailable data from zero, and shows API failure", async () => {
    vi.stubGlobal("fetch", fetchFor({ empty: true }));
    const { unmount } = render(<InsightsPage />);
    expect(
      await screen.findByText(
        "No recorded expenses are available for this period.",
      ),
    ).toBeInTheDocument();
    unmount();

    const failed = fetchFor({ fail: true });
    vi.stubGlobal("fetch", failed);
    render(<InsightsPage />);
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Analytics is temporarily unavailable.",
    );
  });

  it("renders an available zero as zero rather than as missing data", async () => {
    vi.stubGlobal("fetch", fetchFor({ zero: true }));
    render(<InsightsPage />);
    expect(await screen.findByText("Activity summary")).toBeInTheDocument();
    expect(screen.getAllByText("₹0.00")).toHaveLength(2);
    expect(screen.queryByText("No records")).not.toBeInTheDocument();
  });

  it("labels unavailable metrics without rendering placeholder money as zero", async () => {
    vi.stubGlobal("fetch", fetchFor({ unavailable: true }));
    render(<InsightsPage />);
    expect(
      await screen.findByText(
        "Expense category data is unavailable for this period.",
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText("Total recorded expenses: Not available"),
    ).toBeInTheDocument();
    expect(screen.getAllByText("Not available").length).toBeGreaterThan(1);
  });
});
