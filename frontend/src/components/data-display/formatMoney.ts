export function formatMoney(value: string, currency: string): string {
  const match = /^(-?)(\d+)(?:\.(\d{2}))?$/.exec(value);
  if (!match) return `${currency} ${value}`;
  const [, sign, integer, fraction = "00"] = match;
  const grouped = new Intl.NumberFormat("en-IN", {
    maximumFractionDigits: 0,
  }).format(BigInt(integer));
  const currencySymbol =
    new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency,
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    })
      .formatToParts(0)
      .find((part) => part.type === "currency")?.value ?? `${currency} `;
  return `${sign}${currencySymbol}${grouped}.${fraction}`;
}
