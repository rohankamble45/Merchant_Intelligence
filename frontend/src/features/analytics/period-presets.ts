import type { DashboardPeriod } from "../../types/api";

export type PeriodGranularity = "daily" | "weekly" | "monthly";

function kolkataDate(now: Date): string {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(now);
  const part = (type: string) =>
    parts.find((item) => item.type === type)?.value;
  return `${part("year")}-${part("month")}-${part("day")}`;
}

function previousDate(value: string): string {
  const [year, month, day] = value.split("-").map(Number);
  const date = new Date(Date.UTC(year, month - 1, day - 1));
  return date.toISOString().slice(0, 10);
}

export function periodForGranularity(
  granularity: PeriodGranularity,
  now = new Date(),
): DashboardPeriod {
  const end_date = kolkataDate(now);
  if (granularity === "daily") return { start_date: end_date, end_date };
  if (granularity === "monthly") {
    return { start_date: `${end_date.slice(0, 7)}-01`, end_date };
  }

  const [year, month, day] = end_date.split("-").map(Number);
  const weekday = new Date(Date.UTC(year, month - 1, day)).getUTCDay();
  const daysSinceMonday = (weekday + 6) % 7;
  let start_date = end_date;
  for (let index = 0; index < daysSinceMonday; index += 1) {
    start_date = previousDate(start_date);
  }
  return { start_date, end_date };
}
