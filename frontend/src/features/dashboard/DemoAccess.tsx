interface DemoAccessProps {
  message: string;
  onRetry: () => void;
}

export function DemoAccess({ message, onRetry }: DemoAccessProps) {
  return (
    <main className="access-page">
      <section className="access-card">
        <span className="brand-mark" aria-hidden="true">
          MI
        </span>
        <p className="eyebrow">Merchant demo</p>
        <h1>Merchant Intelligence</h1>
        <p>{message}</p>
        <button
          className="button button-primary"
          onClick={onRetry}
          type="button"
        >
          Check again
        </button>
      </section>
    </main>
  );
}
