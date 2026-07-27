export const formatCurrency = (value) => {
  const num = Number(value ?? 0);
  if (!Number.isFinite(num)) return "₹0.00";
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 }).format(num);
};

export const formatMarketCap = (value) => {
  if (value == null || value === "" || value === "N/A" || value === "Infinity" || value === "-Infinity" || value === "NaN") return "—";
  const num = Number(value);
  if (!Number.isFinite(num)) return "—";
  if (num >= 1e12) return `₹${(num / 1e12).toFixed(2)}T`;
  if (num >= 1e9) return `₹${(num / 1e9).toFixed(2)}B`;
  return formatCurrency(num);
};

export const formatPercent = (value) => {
  const num = Number(value ?? 0);
  if (!Number.isFinite(num)) return "0.00%";
  return `${num >= 0 ? "+" : ""}${num.toFixed(2)}%`;
};

export const formatNumber = (value, decimals = 2) => {
  if (value == null || value === "" || value === "N/A" || value === "Infinity" || value === "-Infinity" || value === "NaN") return "—";
  const num = typeof value === "number" ? value : Number(value);
  if (!Number.isFinite(num)) return "—";
  return num.toFixed(decimals);
};
