import { useCallback, useEffect, useState } from "react";
import { DateRangeFilter } from "../../components/data-display/DateRangeFilter";
import { PaginationControls } from "../../components/data-display/PaginationControls";
import { ProvenanceLabels } from "../../components/data-display/ProvenanceLabels";
import { formatMoney } from "../../components/data-display/formatMoney";
import { ErrorPanel } from "../../components/feedback/ErrorPanel";
import {
  merchantDataApi,
  type ListFilters,
} from "../../services/merchant-data-api";
import type {
  Pagination,
  Transaction,
  TransactionStatus,
} from "../../types/api";

const PAGE_SIZE = 25;
const STATUSES: readonly TransactionStatus[] = [
  "SUCCESS",
  "FAILED",
  "PENDING",
  "REFUNDED",
  "PARTIALLY_REFUNDED",
  "REVERSED",
  "UNKNOWN",
];

interface Query {
  filters: ListFilters;
  status: TransactionStatus | "";
}

function formatOccurredAt(value: string, timezone: string): string {
  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: timezone,
  }).format(new Date(value));
}

function displayType(type: Transaction["transaction_type"]): string {
  if (type === "INCOMING") return "Incoming payment";
  if (type === "REFUND") return "Refund event";
  if (type === "REVERSAL") return "Reversal event";
  return "Transaction type not available";
}

interface TransactionsPageProps {
  timezone: string;
  csrfToken: string;
}

export function TransactionsPage({ timezone, csrfToken }: TransactionsPageProps) {
  const [query, setQuery] = useState<Query>({ filters: {}, status: "" });
  const [draftStatus, setDraftStatus] = useState<TransactionStatus | "">("");
  const [items, setItems] = useState<Transaction[]>([]);
  const [pagination, setPagination] = useState<Pagination | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [detail, setDetail] = useState<Transaction | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [detailError, setDetailError] = useState<string | null>(null);
  const [importMessage, setImportMessage] = useState<string | null>(null);
  const [importing, setImporting] = useState(false);

  const importFile = async (file?: File) => {
    if (!file) return;
    setImporting(true);
    setImportMessage(null);
    try {
      const summary = await merchantDataApi.importTransactions(file, csrfToken);
      setImportMessage(`Imported ${summary.accepted}; skipped ${summary.duplicates} duplicates and rejected ${summary.rejected}.`);
      await loadPage(query.filters, query.status, 0, false);
    } catch (cause) {
      setImportMessage(cause instanceof Error ? cause.message : "The workbook could not be imported.");
    } finally {
      setImporting(false);
    }
  };

  const loadPage = useCallback(
    async (
      filters: ListFilters,
      status: TransactionStatus | "",
      offset: number,
      append: boolean,
    ) => {
      setError(null);
      setLoading(!append);
      setLoadingMore(append);
      try {
        const result = await merchantDataApi.listTransactions(
          filters,
          status,
          PAGE_SIZE,
          offset,
        );
        setItems((previous) =>
          append ? [...previous, ...result.items] : result.items,
        );
        setPagination(result.pagination);
      } catch (cause) {
        setError(
          cause instanceof Error
            ? cause.message
            : "Transactions could not be loaded.",
        );
      } finally {
        setLoading(false);
        setLoadingMore(false);
      }
    },
    [],
  );

  useEffect(() => {
    void loadPage({}, "", 0, false);
  }, [loadPage]);

  const applyFilters = (filters: ListFilters) => {
    const next = { filters, status: draftStatus };
    setQuery(next);
    void loadPage(next.filters, next.status, 0, false);
  };

  const loadMore = () => {
    if (!pagination?.has_more || loadingMore) return;
    void loadPage(query.filters, query.status, items.length, true);
  };

  const openDetails = async (transactionId: string) => {
    setSelectedId(transactionId);
    setDetail(null);
    setDetailError(null);
    setDetailLoading(true);
    try {
      setDetail(await merchantDataApi.getTransaction(transactionId));
    } catch (cause) {
      setDetailError(
        cause instanceof Error
          ? cause.message
          : "Transaction details are unavailable.",
      );
    } finally {
      setDetailLoading(false);
    }
  };

  const closeDetails = () => {
    setSelectedId(null);
    setDetail(null);
    setDetailError(null);
  };

  return (
    <div className="management-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Recorded payment data</p>
          <h1>Transactions</h1>
          <p className="page-description">
            Payment records available for this demo merchant.
          </p>
        </div>
        <span className="demo-pill">
          <span aria-hidden="true" /> Observed records
        </span>
      </div>

      <section className="import-panel" aria-label="Import Excel statement">
        <div>
          <h2>Import a UPI or bank statement</h2>
          <p>Upload .xlsx files with Date, Transaction ID or UTR, Amount, and Direction columns. Credits are imported; debits are reported as rejected.</p>
        </div>
        <label className="button button-secondary">
          {importing ? "Importing…" : "Choose Excel file"}
          <input accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" disabled={importing} onChange={(event) => { void importFile(event.target.files?.[0]); event.target.value = ""; }} style={{ display: "none" }} type="file" />
        </label>
        {importMessage && <p role="status">{importMessage}</p>}
      </section>

      <DateRangeFilter
        onApply={applyFilters}
        onStatusChange={(value) =>
          setDraftStatus(value as TransactionStatus | "")
        }
        status={draftStatus}
        statuses={STATUSES}
        disabled={loading}
      />

      {error && (
        <ErrorPanel
          message={error}
          onRetry={() => void loadPage(query.filters, query.status, 0, false)}
        />
      )}
      {loading ? (
        <section className="management-state" aria-busy="true" role="status">
          Loading transactions…
        </section>
      ) : !error && items.length === 0 ? (
        <section className="management-state empty-management-state">
          <h2>No transactions found</h2>
          <p>
            No payment records match these filters. This does not imply there
            was no activity outside this dataset.
          </p>
        </section>
      ) : !error ? (
        <>
          <div className="record-list" aria-label="Transaction records">
            {items.map((item) => (
              <article
                className="record-card transaction-record"
                key={item.transaction_id}
              >
                <div className="record-main">
                  <div className="record-title-line">
                    <h2>{displayType(item.transaction_type)}</h2>
                    <span
                      className={`status-badge status-${item.status.toLowerCase()}`}
                    >
                      {item.status.replaceAll("_", " ").toLowerCase()}
                    </span>
                  </div>
                  <p>{formatOccurredAt(item.occurred_at, timezone)}</p>
                  <div className="record-meta">
                    {item.payment_method && (
                      <span>Payment method: {item.payment_method}</span>
                    )}
                    <ProvenanceLabels values={[item.provenance]} />
                  </div>
                </div>
                <div className="record-side">
                  <strong className="record-amount">
                    {formatMoney(item.amount, item.currency)}
                  </strong>
                  <button
                    className="text-button"
                    onClick={() => void openDetails(item.transaction_id)}
                    type="button"
                  >
                    View details
                  </button>
                </div>
              </article>
            ))}
          </div>
          {pagination && (
            <PaginationControls
              count={items.length}
              hasMore={pagination.has_more}
              loading={loadingMore}
              offset={0}
              onLoadMore={loadMore}
              total={pagination.total}
            />
          )}
        </>
      ) : null}

      {selectedId && (
        <div
          className="dialog-backdrop"
          onClick={closeDetails}
          role="presentation"
        >
          <section
            aria-labelledby="transaction-detail-title"
            aria-modal="true"
            className="detail-dialog"
            onClick={(event) => event.stopPropagation()}
            role="dialog"
          >
            <div className="dialog-heading">
              <div>
                <p className="eyebrow">Recorded transaction</p>
                <h2 id="transaction-detail-title">Transaction details</h2>
              </div>
              <button
                aria-label="Close transaction details"
                className="icon-button"
                onClick={closeDetails}
                type="button"
              >
                ×
              </button>
            </div>
            {detailLoading && <p role="status">Loading transaction details…</p>}
            {detailError && (
              <p className="inline-error" role="alert">
                {detailError}
              </p>
            )}
            {detail && (
              <dl className="detail-list">
                <div>
                  <dt>Amount</dt>
                  <dd>{formatMoney(detail.amount, detail.currency)}</dd>
                </div>
                <div>
                  <dt>Status</dt>
                  <dd>{detail.status.replaceAll("_", " ").toLowerCase()}</dd>
                </div>
                <div>
                  <dt>Type</dt>
                  <dd>{displayType(detail.transaction_type)}</dd>
                </div>
                <div>
                  <dt>Date and time</dt>
                  <dd>{formatOccurredAt(detail.occurred_at, timezone)}</dd>
                </div>
                <div>
                  <dt>Payment method</dt>
                  <dd>{detail.payment_method ?? "Not provided"}</dd>
                </div>
                <div>
                  <dt>Original transaction</dt>
                  <dd>{detail.original_transaction_id ?? "Not linked"}</dd>
                </div>
                <div>
                  <dt>Source</dt>
                  <dd>
                    <ProvenanceLabels values={[detail.provenance]} />
                  </dd>
                </div>
              </dl>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
