import { useState, type FormEvent } from "react";
import type { ListFilters } from "../../services/merchant-data-api";

interface DateRangeFilterProps {
  onApply: (filters: ListFilters) => void;
  disabled?: boolean;
  status?: string;
  onStatusChange?: (status: string) => void;
  statuses?: readonly string[];
}

export function DateRangeFilter({
  onApply,
  disabled = false,
  status,
  onStatusChange,
  statuses = [],
}: DateRangeFilterProps) {
  const [start, setStart] = useState("");
  const [end, setEnd] = useState("");
  const [error, setError] = useState("");

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (Boolean(start) !== Boolean(end) || (start && end && start > end)) {
      setError(
        "Choose both dates and make sure the start is not after the end.",
      );
      return;
    }
    setError("");
    onApply(start && end ? { start_date: start, end_date: end } : {});
  };

  return (
    <form className="management-filters" onSubmit={submit}>
      <label>
        <span>From</span>
        <input
          aria-label="Filter start date"
          disabled={disabled}
          type="date"
          value={start}
          onChange={(event) => setStart(event.target.value)}
        />
      </label>
      <label>
        <span>To</span>
        <input
          aria-label="Filter end date"
          disabled={disabled}
          type="date"
          value={end}
          onChange={(event) => setEnd(event.target.value)}
        />
      </label>
      {onStatusChange && (
        <label>
          <span>Status</span>
          <select
            aria-label="Filter transaction status"
            disabled={disabled}
            onChange={(event) => onStatusChange(event.target.value)}
            value={status}
          >
            <option value="">All statuses</option>
            {statuses.map((value) => (
              <option key={value} value={value}>
                {value.replaceAll("_", " ").toLowerCase()}
              </option>
            ))}
          </select>
        </label>
      )}
      <button
        className="button button-secondary"
        disabled={disabled}
        type="submit"
      >
        Apply filters
      </button>
      {error && (
        <span className="field-error" role="alert">
          {error}
        </span>
      )}
    </form>
  );
}
