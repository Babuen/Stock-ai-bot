import { ResponsiveContainer, Tooltip, Treemap } from "recharts";
import { formatMarketCap, formatPercent } from "../utils/formatters";

function HeatmapCell({ x, y, width, height, symbol, change_percent: change }) {
  const positive = Number(change) >= 0;
  const fill = positive ? "#11875d" : "#d84a57";
  return <g><rect x={x} y={y} width={width} height={height} rx="5" fill={fill} stroke="#0a1220" strokeWidth="3" /><text x={x + width / 2} y={y + height / 2 - 4} textAnchor="middle" fill="white" fontWeight="700" fontSize={Math.min(15, width / 7)}>{width > 55 && height > 36 ? symbol : ""}</text><text x={x + width / 2} y={y + height / 2 + 15} textAnchor="middle" fill="#fff" fontSize="12">{width > 68 && height > 52 ? formatPercent(change) : ""}</text></g>;
}

export default function MarketHeatmap({ stocks }) {
  const data = stocks.filter((s) => Number(s.market_cap) > 0).map((s) => ({ ...s, size: Number(s.market_cap) }));
  return <div className="heatmap"><ResponsiveContainer width="100%" height="100%"><Treemap data={data} dataKey="size" nameKey="symbol" content={<HeatmapCell />}><Tooltip formatter={(value, name, item) => [formatMarketCap(value), `${item.payload.symbol} (${formatPercent(item.payload.change_percent)})`]} /></Treemap></ResponsiveContainer></div>;
}
