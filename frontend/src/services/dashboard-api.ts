import { ApiClientError, apiRequest } from "./api-client";
import type {
  DashboardData,
  DashboardPeriod,
  DashboardSummary,
  DemoSession,
  ExpenseBreakdown,
  Merchant,
} from "../types/api";

function dateParams(period?: DashboardPeriod): string {
  if (!period) return "";
  const params = new URLSearchParams({
    start_date: period.start_date,
    end_date: period.end_date,
  });
  return `?${params.toString()}`;
}

export const dashboardApi = {
  demoMerchantId:
    import.meta.env.VITE_DEMO_MERCHANT_ID ||
    "00000000-0000-4000-8000-000000000001",

  getMerchant(): Promise<Merchant> {
    return apiRequest<{ merchant: Merchant }>("/api/v1/me").then(
      (result) => result.merchant,
    );
  },

  async startDemo(merchantId: string): Promise<DemoSession> {
    const result = await apiRequest<DemoSession>("/api/v1/demo/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ merchant_id: merchantId }),
    });
    return result;
  },

  async getDashboard(period?: DashboardPeriod): Promise<DashboardData> {
    const summary = await apiRequest<DashboardSummary>(
      `/api/v1/dashboard/summary${dateParams(period)}`,
    );
    const resolvedPeriod = period ?? {
      start_date: summary.period.start_date,
      end_date: summary.period.end_date,
    };
    const breakdown = await apiRequest<ExpenseBreakdown>(
      `/api/v1/analytics/expense-breakdown${dateParams(resolvedPeriod)}`,
    );
    return { summary, breakdown };
  },

  isUnauthorized(error: unknown): boolean {
    return error instanceof ApiClientError && error.status === 401;
  },

  getMessage(error: unknown): string {
    return error instanceof Error
      ? error.message
      : "The dashboard could not be loaded.";
  },
};
