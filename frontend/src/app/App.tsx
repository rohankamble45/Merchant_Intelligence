import { useCallback, useEffect, useRef, useState } from "react";
import { dashboardApi } from "../services/dashboard-api";
import type { DashboardData, DashboardPeriod, Merchant } from "../types/api";
import { DashboardContent } from "../features/dashboard/DashboardContent";
import { AppShell } from "../components/layout/AppShell";
import { ErrorPanel } from "../components/feedback/ErrorPanel";
import { LoadingDashboard } from "../components/feedback/LoadingDashboard";
import { DemoAccess } from "../features/dashboard/DemoAccess";
import { TransactionsPage } from "../features/transactions/TransactionsPage";
import { ExpensesPage } from "../features/expenses/ExpensesPage";
import { InsightsPage } from "../features/analytics/InsightsPage";
import { AssistantPage } from "../features/assistant/AssistantPage";

type LoadState = "loading" | "ready" | "error" | "needs-access";
type WorkspaceSection = "overview" | "transactions" | "expenses" | "insights" | "assistant";

export default function App() {
  const [state, setState] = useState<LoadState>("loading");
  const [merchant, setMerchant] = useState<Merchant | null>(null);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [period, setPeriod] = useState<DashboardPeriod | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loadingPeriod, setLoadingPeriod] = useState(false);
  const [csrfToken, setCsrfToken] = useState("");
  const [activeSection, setActiveSection] =
    useState<WorkspaceSection>("overview");
  const csrfRef = useRef("");

  const load = useCallback(async (nextPeriod?: DashboardPeriod) => {
    setState((previous) => (previous === "ready" ? "ready" : "loading"));
    setError(null);
    setLoadingPeriod(Boolean(nextPeriod));
    try {
      let currentMerchant: Merchant;
      const establishDemoSession = async () => {
        if (!dashboardApi.demoMerchantId) {
          setState("needs-access");
          return null;
        }
        const demoSession = await dashboardApi.startDemo(
          dashboardApi.demoMerchantId,
        );
        csrfRef.current = demoSession.csrf_token;
        setCsrfToken(demoSession.csrf_token);
        return dashboardApi.getMerchant();
      };

      if (!csrfRef.current) {
        const resolved = await establishDemoSession();
        if (!resolved) return;
        currentMerchant = resolved;
      } else {
        try {
          currentMerchant = await dashboardApi.getMerchant();
        } catch (cause) {
          if (!dashboardApi.isUnauthorized(cause)) throw cause;
          const resolved = await establishDemoSession();
          if (!resolved) return;
          currentMerchant = resolved;
        }
      }
      setMerchant(currentMerchant);
      const result = await dashboardApi.getDashboard(nextPeriod);
      setDashboard(result);
      setPeriod(nextPeriod ?? null);
      setState("ready");
    } catch (cause) {
      setError(dashboardApi.getMessage(cause));
      setState("error");
    } finally {
      setLoadingPeriod(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  const applyPeriod = (nextPeriod: DashboardPeriod) => {
    void load(nextPeriod);
  };

  if (state === "needs-access") {
    return (
      <DemoAccess
        onRetry={() => void load()}
        message="Demo access is not configured. Set VITE_DEMO_MERCHANT_ID to a seeded demo merchant UUID, then reload."
      />
    );
  }

  return (
    <AppShell
      activeSection={activeSection}
      merchant={merchant}
      onNavigate={setActiveSection}
    >
      {state === "loading" && <LoadingDashboard />}
      {state === "error" && (
        <ErrorPanel
          message={error ?? "The dashboard could not be loaded."}
          onRetry={() => void load(period ?? undefined)}
        />
      )}
      {state === "ready" && activeSection === "overview" && dashboard && (
        <DashboardContent
          dashboard={dashboard}
          loadingPeriod={loadingPeriod}
          onApplyPeriod={applyPeriod}
          onRetry={() => void load(period ?? undefined)}
        />
      )}
      {state === "ready" && activeSection === "transactions" && (
        <TransactionsPage timezone={merchant?.timezone ?? "Asia/Kolkata"} csrfToken={csrfToken} />
      )}
      {state === "ready" && activeSection === "expenses" && (
        <ExpensesPage
          currency={merchant?.currency ?? "INR"}
          csrfToken={csrfToken}
        />
      )}
      {state === "ready" && activeSection === "insights" && <InsightsPage />}
      {state === "ready" && activeSection === "assistant" && <AssistantPage />}
    </AppShell>
  );
}
