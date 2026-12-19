export function LoadingDashboard() {
  return (
    <section
      aria-label="Loading dashboard"
      aria-busy="true"
      className="loading-view"
    >
      <div className="loading-heading skeleton" />
      <div className="loading-filter skeleton" />
      <div className="metric-grid">
        {Array.from({ length: 4 }, (_, index) => (
          <div className="loading-card skeleton" key={index} />
        ))}
      </div>
      <div className="loading-card loading-breakdown skeleton" />
    </section>
  );
}
