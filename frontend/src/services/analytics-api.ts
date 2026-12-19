import { apiRequest } from "./api-client";
import type {
  ComparisonMetric,
  DashboardPeriod,
  ExpenseBreakdown,
  PeriodComparison,
} from "../types/api";

function rangeParams(period: DashboardPeriod): URLSearchParams {
  return new URLSearchParams({
    start_date: period.start_date,
    end_date: period.end_date,
  });
}

export const analyticsApi = {
  getExpenseBreakdown(period: DashboardPeriod): Promise<ExpenseBreakdown> {
    return apiRequest(
      `/api/v1/analytics/expense-breakdown?${rangeParams(period).toString()}`,
    );
  },

  compare(
    metric: ComparisonMetric,
    period: DashboardPeriod,
  ): Promise<PeriodComparison> {
    const params = new URLSearchParams({
      metric,
      current_start_date: period.start_date,
      current_end_date: period.end_date,
    });
    return apiRequest(`/api/v1/analytics/compare?${params.toString()}`);
  },
};
