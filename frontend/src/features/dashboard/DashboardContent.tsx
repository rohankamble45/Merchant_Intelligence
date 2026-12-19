import { useEffect, useState, type FormEvent } from "react";
import { ProvenanceLabels } from "../../components/data-display/ProvenanceLabels";
import { formatMoney } from "../../components/data-display/formatMoney";
import type {
  Availability,
  DashboardData,
  DashboardPeriod,
} from "../../types/api";

interface DashboardContentProps {
  dashboard: DashboardData;
  loadingPeriod: boolean;
  onApplyPeriod: (period: DashboardPeriod) => void;
  onRetry: () => void;
}

function formatDate(value: string): string {
  const [year, month, day] = value.split("-").map(Number);
  return new Intl.DateTimeFormat("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(new Date(Date.UTC(year, month - 1, day)));
}

function AvailabilityNote({ availability }: { availability: Availability }) {
  if (availability === "available") return null;
  const copy: Record<Availability, string> = {
    available: "",
    no_records: "No records were found for this period.",
    partial:
      "Some records could not be included. This summary may be incomplete.",
    unavailable: "This data is not available for the selected period.",
  };
  return (
    <p className={`availability-note availability-${availability}`}>
      {copy[availability]}
    </p>
  );
}

interface MetricCardProps {
  title: string;
  value: string;
  currency: string;
  availability: Availability;
  source: string;
  detail?: string;
}

function MetricCard({
  title,
  value,
  currency,
  availability,
  source,
  detail,
}: MetricCardProps) {
  const display =
    availability === "no_records"
      ? "No records"
      : availability === "unavailable"
        ? "Not available"
        : formatMoney(value, currency);
  return (
    <article className="metric-card">
      <p className="metric-label">{title}</p>
      <p className="metric-value">{display}</p>
      {detail && <p className="metric-detail">{detail}</p>}
      <span className="metric-source">{source}</span>
      {availability === "partial" && (
        <span className="partial-tag">Partial data</span>
      )}
    </article>
  );
}

function PeriodSelector({
  period,
  busy,
  onApply,
}: {
  period: DashboardPeriod;
  busy: boolean;
  onApply: (range: DashboardPeriod) => void;
}) {
  const [startDate, setStartDate] = useState(period.start_date);
  const [endDate, setEndDate] = useState(period.end_date);
  const [validationMessage, setValidationMessage] = useState("");

  useEffect(() => {
    setStartDate(period.start_date);
    setEndDate(period.end_date);
  }, [period.start_date, period.end_date]);

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!startDate || !endDate || startDate > endDate) {
      setValidationMessage("Enter a valid start and end date.");
      return;
    }
    setValidationMessage("");
    onApply({ start_date: startDate, end_date: endDate });
  };

  return (
    <form className="period-selector" onSubmit={submit}>
      <div className="period-current">
        <span className="period-caption">Reporting period</span>
        <strong>
          {formatDate(period.start_date)} – {formatDate(period.end_date)}
        </strong>
      </div>
      <label>
        <span>From</span>
        <input
          aria-label="Start date"
          type="date"
          value={startDate}
          onChange={(event) => setStartDate(event.target.value)}
        />
      </label>
      <label>
        <span>To</span>
        <input
          aria-label="End date"
          type="date"
          value={endDate}
          onChange={(event) => setEndDate(event.target.value)}
        />
      </label>
      <button className="button button-secondary" disabled={busy} type="submit">
        {busy ? "Updating…" : "Apply dates"}
      </button>
      {validationMessage && (
        <span className="field-error" role="alert">
          {validationMessage}
        </span>
      )}
    </form>
  );
}

export function DashboardContent({
  dashboard,
  loadingPeriod,
  onApplyPeriod,
  onRetry,
}: DashboardContentProps) {
  const { summary, breakdown } = dashboard;
  const transactionCount = summary.collections.successful_transaction_count;
  return (
    <div className="dashboard-view" aria-busy={loadingPeriod}>
      <div className="page-heading">
        <div>
          <p className="eyebrow">Overview</p>
          <h1>Your business at a glance</h1>
          <p className="page-description">
            A view of payment records and expenses recorded in this demo.
          </p>
        </div>
        <span className="demo-pill">
          <span aria-hidden="true" /> Demo data
        </span>
      </div>

      <PeriodSelector
        busy={loadingPeriod}
        onApply={onApplyPeriod}
        period={{
          start_date: summary.period.start_date,
          end_date: summary.period.end_date,
        }}
      />

      {loadingPeriod && (
        <div className="updating-banner" role="status">
          Updating all dashboard figures for the selected period…
        </div>
      )}

      <section
        aria-labelledby="collections-heading"
        className="dashboard-section"
      >
        <div className="section-heading">
          <div>
            <p className="eyebrow">Payment activity</p>
            <h2 id="collections-heading">Collections</h2>
          </div>
          <ProvenanceLabels values={summary.collections.provenance} />
        </div>
        <AvailabilityNote availability={summary.collections.availability} />
        <div className="metric-grid">
          <MetricCard
            title="Gross collections"
            value={summary.collections.gross_collections}
            currency={summary.currency}
            availability={summary.collections.availability}
            source="Successful incoming payments"
            detail={
              summary.collections.availability === "available" ||
              summary.collections.availability === "partial"
                ? `${transactionCount.toLocaleString("en-IN")} successful transactions`
                : undefined
            }
          />
          <MetricCard
            title="Refunds"
            value={summary.collections.refund_total}
            currency={summary.currency}
            availability={summary.collections.availability}
            source="Recorded refund events"
          />
          <MetricCard
            title="Reversals"
            value={summary.collections.reversal_total}
            currency={summary.currency}
            availability={summary.collections.availability}
            source="Recorded reversal events"
          />
          <MetricCard
            title="Net collections"
            value={summary.collections.net_collections}
            currency={summary.currency}
            availability={summary.collections.availability}
            source="Backend-calculated from payment records"
          />
        </div>
        {summary.collections.availability !== "no_records" &&
          summary.collections.availability !== "unavailable" && (
            <div
              className="transaction-counts"
              aria-label="Other transaction statuses"
            >
              <span>
                <strong>
                  {summary.collections.failed_transaction_count.toLocaleString(
                    "en-IN",
                  )}
                </strong>{" "}
                failed
              </span>
              <span>
                <strong>
                  {summary.collections.pending_transaction_count.toLocaleString(
                    "en-IN",
                  )}
                </strong>{" "}
                pending
              </span>
              <span>
                Failed and pending payments are excluded from collections.
              </span>
            </div>
          )}
      </section>

      <section aria-labelledby="expenses-heading" className="dashboard-section">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Merchant-entered costs</p>
            <h2 id="expenses-heading">Recorded expenses</h2>
          </div>
          <ProvenanceLabels values={summary.recorded_expenses.provenance} />
        </div>
        <AvailabilityNote
          availability={summary.recorded_expenses.availability}
        />
        <div className="expense-total-card">
          <MetricCard
            title="Total recorded expenses"
            value={summary.recorded_expenses.total}
            currency={summary.currency}
            availability={summary.recorded_expenses.availability}
            source="Expenses entered by the merchant"
            detail={
              summary.recorded_expenses.availability === "available" ||
              summary.recorded_expenses.availability === "partial"
                ? `${summary.recorded_expenses.expense_count.toLocaleString("en-IN")} recorded entries`
                : undefined
            }
          />
        </div>

        <div className="category-panel">
          <div className="category-heading">
            <div>
              <h3>Expense breakdown</h3>
              <p>Recorded expenses by category</p>
            </div>
            <ProvenanceLabels values={breakdown.provenance} />
          </div>
          <AvailabilityNote availability={breakdown.availability} />
          {breakdown.availability === "no_records" ? (
            <p className="empty-note">
              No expense records are available for this period.
            </p>
          ) : breakdown.availability === "unavailable" ? (
            <p className="empty-note">
              Expense categories are not available for this period.
            </p>
          ) : breakdown.categories.length === 0 ? (
            <p className="empty-note">No expense categories are available.</p>
          ) : (
            <ul className="category-list">
              {breakdown.categories.map((category) => (
                <li className="category-row" key={category.category_id}>
                  <span className="category-dot" aria-hidden="true" />
                  <span className="category-name">
                    {category.category_name}
                    <small>
                      {category.expense_count.toLocaleString("en-IN")} entries
                    </small>
                  </span>
                  <strong className="category-amount">
                    {formatMoney(category.amount, breakdown.currency)}
                  </strong>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>

      <footer className="dashboard-footer">
        Figures cover only recorded payment data and expenses entered in this
        application. They do not represent all income, costs, profit, or
        available cash.
        <button className="text-button" onClick={onRetry} type="button">
          Refresh dashboard
        </button>
      </footer>
    </div>
  );
}
