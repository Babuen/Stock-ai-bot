import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { formatCurrency } from "../utils/formatters";

export default function PriceHistoryChart({ data }) {
  if (!data.length) return <div className="chart-empty">No history is available for this period.</div>;
  return <div className="price-chart"><ResponsiveContainer width="100%" height="100%"><LineChart data={data} margin={{ top: 12, right: 10, bottom: 0, left: 0 }}><CartesianGrid stroke="#e7ebf2" strokeDasharray="4 4" vertical={false} /><XAxis dataKey="date" tick={{ fontSize: 11 }} tickLine={false} axisLine={false} minTickGap={30} /><YAxis domain={["auto", "auto"]} tickFormatter={(v) => `₹${Math.round(v)}`} tick={{ fontSize: 11 }} tickLine={false} axisLine={false} width={62} /><Tooltip formatter={(value) => [formatCurrency(value), "Close"]} /><Line type="monotone" dataKey="close" stroke="#635bff" strokeWidth={3} dot={false} activeDot={{ r: 5 }} /></LineChart></ResponsiveContainer></div>;
}
