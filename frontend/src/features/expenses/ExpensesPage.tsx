import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type FormEvent,
} from "react";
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
  CreateExpenseInput,
  Expense,
  ExpenseCategory,
  Pagination,
} from "../../types/api";

const PAGE_SIZE = 25;

interface ExpensesPageProps {
  currency: string;
  csrfToken: string;
}

interface Query {
  filters: ListFilters;
}

function todayInReportingTimezone(): string {
  return new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).format(new Date());
}

function newIdempotencyKey(): string {
  return crypto.randomUUID();
}

function validMoneyText(value: string): boolean {
  return /^(?:0|[1-9]\d{0,11})\.\d{2}$/.test(value) && value !== "0.00";
}

function validDateText(value: string): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(value)) return false;
  const date = new Date(`${value}T00:00:00Z`);
  return (
    !Number.isNaN(date.valueOf()) && date.toISOString().slice(0, 10) === value
  );
}

export function ExpensesPage({ currency, csrfToken }: ExpensesPageProps) {
  const [query, setQuery] = useState<Query>({ filters: {} });
  const [items, setItems] = useState<Expense[]>([]);
  const [pagination, setPagination] = useState<Pagination | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadingMore, setLoadingMore] = useState(false);
  const [listError, setListError] = useState<string | null>(null);
  const [categories, setCategories] = useState<ExpenseCategory[]>([]);
  const [categoryError, setCategoryError] = useState<string | null>(null);
  const [amount, setAmount] = useState("");
  const [categoryId, setCategoryId] = useState("");
  const [expenseDate, setExpenseDate] = useState(todayInReportingTimezone);
  const [description, setDescription] = useState("");
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const inFlight = useRef(false);
  const idempotency = useRef<{ signature: string; key: string } | null>(null);

  const loadPage = useCallback(
    async (filters: ListFilters, offset: number, append: boolean) => {
      setListError(null);
      setLoading(!append);
      setLoadingMore(append);
      try {
        const result = await merchantDataApi.listExpenses(
          filters,
          PAGE_SIZE,
          offset,
        );
        setItems((previous) =>
          append ? [...previous, ...result.items] : result.items,
        );
        setPagination(result.pagination);
      } catch (cause) {
        setListError(
          cause instanceof Error
            ? cause.message
            : "Expenses could not be loaded.",
        );
      } finally {
        setLoading(false);
        setLoadingMore(false);
      }
    },
    [],
  );

  const loadCategories = useCallback(async () => {
    setCategoryError(null);
    try {
      const result = await merchantDataApi.listExpenseCategories();
      setCategories(result.items.filter((category) => category.is_active));
    } catch (cause) {
      setCategoryError(
        cause instanceof Error
          ? cause.message
          : "Expense categories could not be loaded.",
      );
    }
  }, []);

  useEffect(() => {
    void loadPage({}, 0, false);
    void loadCategories();
  }, [loadCategories, loadPage]);

  const applyFilters = (filters: ListFilters) => {
    setQuery({ filters });
    void loadPage(filters, 0, false);
  };

  const loadMore = () => {
    if (!pagination?.has_more || loadingMore) return;
    void loadPage(query.filters, items.length, true);
  };

  const clearForm = () => {
    setAmount("");
    setCategoryId("");
    setExpenseDate(todayInReportingTimezone());
    setDescription("");
    setFieldErrors({});
    idempotency.current = null;
  };

  const submitExpense = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (inFlight.current) return;
    setSubmitError(null);
    setSuccess(null);
    const errors: Record<string, string> = {};
    if (!validMoneyText(amount))
      errors.amount =
        "Enter a positive amount with exactly two decimal places.";
    if (
      !categoryId ||
      !categories.some((category) => category.category_id === categoryId)
    ) {
      errors.category_id = "Choose an available expense category.";
    }
    if (!validDateText(expenseDate))
      errors.expense_date = "Enter a valid expense date.";
    if (description.length > 500)
      errors.description = "Description must be 500 characters or fewer.";
    if (currency !== "INR")
      errors.currency = "Expense entry is currently available in INR only.";
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      return;
    }
    setFieldErrors({});

    const input: CreateExpenseInput = {
      amount,
      currency: "INR",
      category_id: categoryId,
      expense_date: expenseDate,
      ...(description.trim() ? { description: description.trim() } : {}),
    };
    const signature = JSON.stringify(input);
    if (idempotency.current?.signature !== signature) {
      idempotency.current = { signature, key: newIdempotencyKey() };
    }

    inFlight.current = true;
    setSubmitting(true);
    try {
      const saved = await merchantDataApi.createExpense(
        input,
        idempotency.current.key,
        csrfToken,
      );
      setSuccess(
        `Expense saved: ${formatMoney(saved.amount, saved.currency)} in ${saved.category_name}.`,
      );
      clearForm();
      await loadPage(query.filters, 0, false);
    } catch (cause) {
      setSubmitError(
        cause instanceof Error
          ? cause.message
          : "The expense could not be saved. Your entries are still here.",
      );
    } finally {
      inFlight.current = false;
      setSubmitting(false);
    }
  };

  return (
    <div className="management-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">Merchant-entered data</p>
          <h1>Expenses</h1>
          <p className="page-description">
            Record and review expenses entered for this merchant.
          </p>
        </div>
        <span className="demo-pill">
          <span aria-hidden="true" /> Recorded expenses
        </span>
      </div>

      <section
        aria-labelledby="add-expense-title"
        className="expense-form-panel"
      >
        <div className="section-heading">
          <div>
            <p className="eyebrow">Manual entry</p>
            <h2 id="add-expense-title">Add an expense</h2>
          </div>
          <ProvenanceLabels values={["merchant_entered"]} />
        </div>
        {categoryError && (
          <div className="inline-warning" role="alert">
            <span>{categoryError}</span>
            <button
              className="text-button"
              onClick={() => void loadCategories()}
              type="button"
            >
              Retry categories
            </button>
          </div>
        )}
        {submitError && (
          <p className="form-feedback form-feedback-error" role="alert">
            {submitError}
          </p>
        )}
        {success && (
          <p className="form-feedback form-feedback-success" role="status">
            {success}
          </p>
        )}
        <form
          className="expense-form"
          onSubmit={(event) => void submitExpense(event)}
          noValidate
        >
          <label>
            <span>
              Amount <strong aria-hidden="true">*</strong>
            </span>
            <div className="amount-input-wrap">
              <span aria-hidden="true">
                {currency === "INR" ? "₹" : currency}
              </span>
              <input
                aria-describedby={
                  fieldErrors.amount ? "expense-amount-error" : undefined
                }
                aria-invalid={Boolean(fieldErrors.amount)}
                aria-label="Expense amount in INR"
                autoComplete="off"
                inputMode="decimal"
                maxLength={15}
                placeholder="0.00"
                value={amount}
                onChange={(event) => setAmount(event.target.value)}
              />
            </div>
            {fieldErrors.amount && (
              <small className="field-error" id="expense-amount-error">
                {fieldErrors.amount}
              </small>
            )}
          </label>
          <label>
            <span>
              Category <strong aria-hidden="true">*</strong>
            </span>
            <select
              aria-invalid={Boolean(fieldErrors.category_id)}
              aria-label="Expense category"
              disabled={categories.length === 0 || submitting}
              value={categoryId}
              onChange={(event) => setCategoryId(event.target.value)}
            >
              <option value="">Select a category</option>
              {categories.map((category) => (
                <option key={category.category_id} value={category.category_id}>
                  {category.name}
                </option>
              ))}
            </select>
            {fieldErrors.category_id && (
              <small className="field-error">{fieldErrors.category_id}</small>
            )}
          </label>
          <label>
            <span>
              Expense date <strong aria-hidden="true">*</strong>
            </span>
            <input
              aria-invalid={Boolean(fieldErrors.expense_date)}
              aria-label="Expense date"
              type="date"
              value={expenseDate}
              onChange={(event) => setExpenseDate(event.target.value)}
            />
            {fieldErrors.expense_date && (
              <small className="field-error">{fieldErrors.expense_date}</small>
            )}
          </label>
          <label className="description-field">
            <span>
              Description <small>Optional</small>
            </span>
            <textarea
              aria-invalid={Boolean(fieldErrors.description)}
              aria-label="Expense description (optional)"
              maxLength={500}
              rows={3}
              value={description}
              onChange={(event) => setDescription(event.target.value)}
            />
            <small className="description-count">
              {description.length}/500
            </small>
            {fieldErrors.description && (
              <small className="field-error">{fieldErrors.description}</small>
            )}
          </label>
          {fieldErrors.currency && (
            <p className="field-error" role="alert">
              {fieldErrors.currency}
            </p>
          )}
          <div className="form-actions">
            <span className="form-hint">
              Saved against your authenticated demo merchant.
            </span>
            <button
              className="button button-primary"
              disabled={
                submitting || categories.length === 0 || Boolean(categoryError)
              }
              type="submit"
            >
              {submitting ? "Saving…" : "Save expense"}
            </button>
          </div>
        </form>
      </section>

      <section
        aria-labelledby="expense-list-title"
        className="dashboard-section"
      >
        <div className="section-heading">
          <div>
            <p className="eyebrow">Manual entries</p>
            <h2 id="expense-list-title">Expense history</h2>
          </div>
          <ProvenanceLabels values={["merchant_entered"]} />
        </div>
        <DateRangeFilter onApply={applyFilters} disabled={loading} />
        {listError && (
          <ErrorPanel
            message={listError}
            onRetry={() => void loadPage(query.filters, 0, false)}
          />
        )}
        {loading ? (
          <section className="management-state" aria-busy="true" role="status">
            Loading expenses…
          </section>
        ) : !listError && items.length === 0 ? (
          <section className="management-state empty-management-state">
            <h3>No recorded expenses</h3>
            <p>
              Expenses entered here will appear in this list. This is not a
              complete record of all business costs.
            </p>
          </section>
        ) : !listError ? (
          <>
            <div className="record-list" aria-label="Recorded expenses">
              {items.map((item) => (
                <ExpenseRow expense={item} key={item.expense_id} />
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
      </section>
    </div>
  );
}

function ExpenseRow({ expense }: { expense: Expense }) {
  return (
    <article className="record-card expense-record">
      <div className="record-main">
        <div className="record-title-line">
          <h3>{expense.category_name}</h3>
        </div>
        <p>
          {expense.expense_date}
          {expense.description ? ` · ${expense.description}` : ""}
        </p>
        <ProvenanceLabels values={[expense.provenance]} />
      </div>
      <strong className="record-amount">
        {formatMoney(expense.amount, expense.currency)}
      </strong>
    </article>
  );
}
