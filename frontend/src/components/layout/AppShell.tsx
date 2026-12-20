import type { ReactNode } from "react";
import type { Merchant } from "../../types/api";

interface AppShellProps {
  merchant: Merchant | null;
  children: ReactNode;
  activeSection: "overview" | "transactions" | "expenses" | "insights" | "assistant";
  onNavigate: (
    section: "overview" | "transactions" | "expenses" | "insights" | "assistant",
  ) => void;
}

export function AppShell({
  merchant,
  children,
  activeSection,
  onNavigate,
}: AppShellProps) {
  return (
    <div className="workspace">
      <aside className="sidebar" aria-label="Workspace navigation">
        <a
          className="brand"
          href="#overview"
          aria-label="Merchant Intelligence overview"
        >
          <span className="brand-mark" aria-hidden="true">
            MI
          </span>
          <span>
            Merchant
            <br />
            Intelligence
          </span>
        </a>
        <nav aria-label="Main navigation" className="primary-nav">
          <button
            aria-current={activeSection === "overview" ? "page" : undefined}
            className={`nav-link ${activeSection === "overview" ? "active" : ""}`}
            onClick={() => onNavigate("overview")}
            type="button"
          >
            Overview
          </button>
          <button
            aria-current={activeSection === "transactions" ? "page" : undefined}
            className={`nav-link ${activeSection === "transactions" ? "active" : ""}`}
            onClick={() => onNavigate("transactions")}
            type="button"
          >
            Transactions
          </button>
          <button
            aria-current={activeSection === "expenses" ? "page" : undefined}
            className={`nav-link ${activeSection === "expenses" ? "active" : ""}`}
            onClick={() => onNavigate("expenses")}
            type="button"
          >
            Expenses
          </button>
          <button
            aria-current={activeSection === "insights" ? "page" : undefined}
            className={`nav-link ${activeSection === "insights" ? "active" : ""}`}
            onClick={() => onNavigate("insights")}
            type="button"
          >
            Insights
          </button>
          <button
            aria-current={activeSection === "assistant" ? "page" : undefined}
            className={`nav-link ${activeSection === "assistant" ? "active" : ""}`}
            onClick={() => onNavigate("assistant")}
            type="button"
          >
            Ask AI
          </button>
        </nav>
        <div className="sidebar-footnote">
          Demo workspace · recorded data only
        </div>
      </aside>
      <div className="main-column">
        <header className="topbar">
          <span className="mobile-brand">Merchant Intelligence</span>
          <div className="identity" aria-label="Current demo merchant">
            <span className="identity-avatar" aria-hidden="true">
              {merchant?.display_name.slice(0, 1) ?? "D"}
            </span>
            <span className="identity-copy">
              <strong>{merchant?.display_name ?? "Demo merchant"}</strong>
              <small>Demo account</small>
            </span>
          </div>
        </header>
        <main id="overview" className="page-content">
          {children}
        </main>
      </div>
    </div>
  );
}
