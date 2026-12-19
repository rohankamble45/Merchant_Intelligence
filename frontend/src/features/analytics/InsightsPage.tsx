import { useCallback, useEffect, useState } from "react";
import { ErrorPanel } from "../../components/feedback/ErrorPanel";
import { ProvenanceLabels } from "../../components/data-display/ProvenanceLabels";
import { formatMoney } from "../../components/data-display/formatMoney";
import { analyticsApi } from "../../services/analytics-api";
import type {
  Availability,
  DashboardPeriod,
  ExpenseBreakdown,
  PeriodComparison,
} from "../../types/api";
import { periodForGranularity, type PeriodGranularity } from "./period-presets";

interface InsightsData {
  breakdown: ExpenseBreakdown;
  collections: PeriodComparison;
  expenses: PeriodComparison;
  transactions: PeriodComparison;
}

const granularityLabels: Record<PeriodGranularity, string> = {
  daily: "Daily",
  weekly: "Weekly",
  monthly: "Monthly",
};

function formatDate(value: string): string {
  const [year, month, day] = value.split("-").map(Number);
  return new Intl.DateTimeFormat("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(new Date(Date.UTC(year, month - 1, day)));
}

function periodLabel(period: DashboardPeriod): string {
  return formatDate(period.start_date) + " – " + formatDate(period.end_date);
}

function AvailabilityMessage({ availability }: { availability: Availability }) {
  if (availability === "available") return null;
  const message: Record<Exclude<Availability, "available">, string> = {
    no_records: "No records were found for this period.",
    partial: "Some records were excluded; this result may be incomplete.",
    unavailable: "This metric is unavailable for this period.",
  };
  return (
    <p className={"availability-note availability-" + availability}>
      {message[availability]}
    </p>
  );
}

function comparisonValue(
  result: PeriodComparison,
  item: PeriodComparison["current"],
): string {
  if (item.availability === "unavailable") return "Not available";
  if (item.availability === "no_records") return "No records";
  if (result.metric === "successful_transaction_count")
    return Number(item.value).toLocaleString("en-IN");
  return result.currency
    ? formatMoney(String(item.value), result.currency)
    : "Not available";
}

function ChangeText({ result }: { result: PeriodComparison }) {
  if (result.absolute_change === null) return <span>Change unavailable</span>;
  const change =
    result.metric === "successful_transaction_count"
      ? Number(result.absolute_change).toLocaleString("en-IN")
      : result.currency
        ? formatMoney(String(result.absolute_change), result.currency)
        : String(result.absolute_change);
  const direction =
    typeof result.absolute_change === "number"
      ? Math.sign(result.absolute_change)
      : result.absolute_change.startsWith("-")
        ? -1
        : result.absolute_change === "0" || result.absolute_change === "0.00"
          ? 0
          : 1;
  const signed = direction > 0 ? "+" + change : change;
  const percentLabel =
    result.percentage_change === null
      ? result.percentage_change_reason === "zero_comparison_baseline"
        ? "Percentage change unavailable because the comparison period was zero."
        : "Percentage change unavailable."
      : (result.percentage_change.startsWith("-") ? "" : "+") +
        result.percentage_change +
        "%";
  return (
    <span className={direction < 0 ? "change-negative" : "change-positive"}>
      {signed} · {percentLabel}
    </span>
  );
}

function ComparisonCard({
  title,
  result,
}: {
  title: string;
  result: PeriodComparison;
}) {
  return (
    <article className="comparison-card">
      <h3>{title}</h3>
      <dl>
        <div>
          <dt>Current period</dt>
          <dd>{comparisonValue(result, result.current)}</dd>
        </div>
        <div>
          <dt>Previous period</dt>
          <dd>{comparisonValue(result, result.comparison)}</dd>
        </div>
        <div>
          <dt>Change</dt>
          <dd>
            <ChangeText result={result} />
          </dd>
        </div>
      </dl>
      <div className="comparison-provenance">
        <ProvenanceLabels
          values={[
            ...new Set([
              ...result.current.provenance,
              ...result.comparison.provenance,
            ]),
          ]}
        />
      </div>
      <AvailabilityMessage availability={result.current.availability} />
      <AvailabilityMessage availability={result.comparison.availability} />
    </article>
  );
}

function amountMinorUnits(amount: string): bigint {
  if (!/^\d+(?:\.\d{1,2})?$/.test(amount)) return 0n;
  const [whole, fraction = ""] = amount.split(".");
  return BigInt(whole) * 100n + BigInt(fraction.padEnd(2, "0"));
}

function CategoryChart({ breakdown }: { breakdown: ExpenseBreakdown }) {
  const maxAmount = breakdown.categories.reduce((max, category) => {
    const value = amountMinorUnits(category.amount);
    return value > max ? value : max;
  }, 0n);
  return (
    <div className="analytics-category-layout">
      <ul
        className="analytics-category-chart"
        aria-label="Expenses by category"
      >
        {breakdown.categories.map((category) => {
          // Relative width is visual geometry only; amounts remain backend values.
          const width =
            maxAmount === 0n
              ? 0
              : Number((amountMinorUnits(category.amount) * 100n) / maxAmount);
          return (
            <li key={category.category_id}>
              <div className="analytics-category-label">
                <span>{category.category_name}</span>
                <strong>
                  {formatMoney(category.amount, breakdown.currency)}
                </strong>
              </div>
              <div className="analytics-bar-track" aria-hidden="true">
                <span style={{ width: width + "%" }} />
              </div>
              <small>{category.expense_count} recorded entries</small>
            </li>
          );
        })}
      </ul>
      <p className="analytics-chart-note">
        Bar lengths compare category amounts. Exact backend values are shown
        above each bar.
      </p>
    </div>
  );
}

export function InsightsPage() {
  const [granularity, setGranularity] = useState<PeriodGranularity>("monthly");
  const [period, setPeriod] = useState<DashboardPeriod>(() =>
    periodForGranularity("monthly"),
  );
  const [data, setData] = useState<InsightsData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async (range: DashboardPeriod) => {
    setLoading(true);
    setError(null);
    try {
      const [breakdown, collections, expenses, transactions] =
        await Promise.all([
          analyticsApi.getExpenseBreakdown(range),
          analyticsApi.compare("collections", range),
          analyticsApi.compare("recorded_expenses", range),
          analyticsApi.compare("successful_transaction_count", range),
        ]);
      setData({ breakdown, collections, expenses, transactions });
      setPeriod(range);
    } catch (cause) {
      setError(
        cause instanceof Error
          ? cause.message
          : "Insights could not be loaded.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load(periodForGranularity("monthly"));
  }, [load]);
  const selectGranularity = (next: PeriodGranularity) => {
    setGranularity(next);
    void load(periodForGranularity(next));
  };
  const currentPeriod = data?.collections.periods.current;
  const comparisonPeriod = data?.collections.periods.comparison;

  return (
    <div className="insights-view" aria-busy={loading}>
      <div className="page-heading">
        <div>
          <p className="eyebrow">Insights</p>
          <h1>Period comparison</h1>
          <p className="page-description">
            Compare recorded payment activity and merchant-entered expenses.
          </p>
        </div>
        <span className="demo-pill">
          <span aria-hidden="true" /> Recorded data
        </span>
      </div>
      <section className="analytics-period-panel" aria-label="Reporting period">
        <fieldset className="granularity-picker">
          <legend>Reporting window</legend>
          {(Object.keys(granularityLabels) as PeriodGranularity[]).map(
            (option) => (
              <button
                aria-pressed={granularity === option}
                className={granularity === option ? "selected" : ""}
                disabled={loading}
                key={option}
                onClick={() => selectGranularity(option)}
                type="button"
              >
                {granularityLabels[option]}
              </button>
            ),
          )}
        </fieldset>
        <p>
          {currentPeriod
            ? "Current: " + periodLabel(currentPeriod)
            : "Selected dates: " + periodLabel(period)}
        </p>
        {comparisonPeriod && (
          <p>Compared with: {periodLabel(comparisonPeriod)}</p>
        )}
        <small>Dates use the Asia/Kolkata reporting calendar.</small>
      </section>
      {loading && (
        <div className="management-state" role="status">
          Loading period insights…
        </div>
      )}
      {!loading && error && (
        <ErrorPanel message={error} onRetry={() => void load(period)} />
      )}
      {!loading && data && (
        <>
          <section
            aria-labelledby="comparison-heading"
            className="dashboard-section"
          >
            <div className="section-heading">
              <div>
                <p className="eyebrow">Current versus previous</p>
                <h2 id="comparison-heading">Activity summary</h2>
              </div>
            </div>
            <div className="comparison-grid">
              <ComparisonCard
                title="Net collections"
                result={data.collections}
              />
              <ComparisonCard
                title="Recorded expenses"
                result={data.expenses}
              />
              <ComparisonCard
                title="Successful transactions"
                result={data.transactions}
              />
            </div>
          </section>
          <section
            aria-labelledby="breakdown-heading"
            className="dashboard-section"
          >
            <div className="section-heading">
              <div>
                <p className="eyebrow">Merchant-entered costs</p>
                <h2 id="breakdown-heading">Expense category breakdown</h2>
              </div>
              <ProvenanceLabels values={data.breakdown.provenance} />
            </div>
            <p className="analytics-total">
              Total recorded expenses:{" "}
              {data.breakdown.availability === "unavailable"
                ? "Not available"
                : data.breakdown.availability === "no_records"
                  ? "No records"
                  : formatMoney(
                      data.breakdown.recorded_expense_total,
                      data.breakdown.currency,
                    )}
              {(data.breakdown.availability === "available" ||
                data.breakdown.availability === "partial") && (
                <span> · {data.breakdown.expense_count} entries</span>
              )}
            </p>
            <AvailabilityMessage availability={data.breakdown.availability} />
            {data.breakdown.availability === "unavailable" ? (
              <p className="management-state">
                Expense category data is unavailable for this period.
              </p>
            ) : data.breakdown.availability === "no_records" ? (
              <p className="management-state">
                No recorded expenses are available for this period.
              </p>
            ) : data.breakdown.categories.length === 0 ? (
              <p className="management-state">
                No category values are available for this period.
              </p>
            ) : (
              <div className="category-panel">
                <CategoryChart breakdown={data.breakdown} />
              </div>
            )}
            {data.breakdown.excluded_record_count > 0 && (
              <p className="availability-note availability-partial">
                {data.breakdown.excluded_record_count} records were excluded
                from this breakdown.
              </p>
            )}
          </section>
          <footer className="dashboard-footer">
            Collections reflect recorded payment transactions. Expenses are
            those entered in this demo; these figures do not represent all
            income, costs, profit, or available cash.
          </footer>
        </>
      )}
    </div>
  );
}
