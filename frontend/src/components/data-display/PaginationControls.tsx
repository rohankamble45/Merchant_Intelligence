interface PaginationControlsProps {
  offset: number;
  count: number;
  total: number;
  hasMore: boolean;
  loading: boolean;
  onLoadMore: () => void;
}

export function PaginationControls({
  offset,
  count,
  total,
  hasMore,
  loading,
  onLoadMore,
}: PaginationControlsProps) {
  const first = count === 0 ? 0 : offset + 1;
  const last = offset + count;
  return (
    <div className="pagination-row">
      <span>
        Showing {first.toLocaleString("en-IN")}–{last.toLocaleString("en-IN")}{" "}
        of {total.toLocaleString("en-IN")}
      </span>
      {hasMore && (
        <button
          className="button button-secondary"
          disabled={loading}
          onClick={onLoadMore}
          type="button"
        >
          {loading ? "Loading…" : "Load more"}
        </button>
      )}
    </div>
  );
}
