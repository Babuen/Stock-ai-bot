import { useNavigate } from "react-router-dom";
import { ResponsiveContainer, Tooltip, Treemap } from "recharts";
import { formatCurrency, formatMarketCap, formatPercent } from "../utils/formatters";

function HeatmapTooltip({ active, payload }) {
  if (!active || !payload || !payload.length) return null;
  const data = payload[0].payload;
  const up = Number(data.change_percent) >= 0;
  return (
    <div
      className="heatmap-custom-tooltip"
      style={{
        background: "#0f172a",
        color: "#f8fafc",
        padding: "12px 14px",
        borderRadius: "10px",
        boxShadow: "0 10px 25px rgba(0,0,0,0.4)",
        border: "1px solid #334155",
        minWidth: "210px",
        fontSize: "12px",
        pointerEvents: "none",
        zIndex: 1000,
      }}
    >
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          marginBottom: "6px",
          borderBottom: "1px solid #1e293b",
          paddingBottom: "6px",
          gap: "12px",
        }}
      >
        <strong
          style={{
            fontSize: "15px",
            color: "#ffffff",
            fontFamily: "Manrope, sans-serif",
          }}
        >
          {data.symbol}
        </strong>
        <span
          style={{
            background: up ? "rgba(17,135,93,0.25)" : "rgba(216,74,87,0.25)",
            color: up ? "#34d399" : "#f87171",
            padding: "2px 8px",
            borderRadius: "4px",
            fontWeight: "700",
            fontSize: "12px",
          }}
        >
          {up ? "↗" : "↘"} {formatPercent(data.change_percent)}
        </span>
      </div>
      {data.name && (
        <div
          style={{
            color: "#94a3b8",
            fontSize: "12px",
            marginBottom: "8px",
            fontWeight: "600",
            whiteSpace: "normal",
            maxWidth: "240px",
          }}
        >
          {data.name}
        </div>
      )}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1fr auto",
          gap: "6px 16px",
          lineHeight: "1.5",
        }}
      >
        <span style={{ color: "#64748b" }}>Current Price:</span>
        <strong style={{ textAlign: "right" }}>{formatCurrency(data.price)}</strong>
        <span style={{ color: "#64748b" }}>Market Cap:</span>
        <strong style={{ textAlign: "right" }}>
          {formatMarketCap(data.market_cap)}
        </strong>
        {data.sector && (
          <>
            <span style={{ color: "#64748b" }}>Sector:</span>
            <strong style={{ textAlign: "right" }}>{data.sector}</strong>
          </>
        )}
      </div>
    </div>
  );
}

function HeatmapCell({ x, y, width, height, symbol, change_percent: change, onStockClick }) {
  const positive = Number(change) >= 0;
  const fill = positive ? "#11875d" : "#d84a57";
  const displaySymbol = symbol ? symbol.replace(/\.(NS|BO)$/i, "") : "";

  // 1. Responsive size thresholds
  const isLarge = width >= 75 && height >= 50;
  const isMedium = !isLarge && width >= 38 && height >= 22;

  // 2. Dynamic font size (clamped between 10px and 16px)
  let symbolFontSize = Math.min(16, Math.max(10, Math.floor(Math.min(width / 4.5, height / 2.2))));

  // 3. Label clipping & overflow prevention
  const estimatedTextWidth = displaySymbol.length * (symbolFontSize * 0.58);
  if (estimatedTextWidth > width - 6) {
    symbolFontSize = Math.max(9, Math.floor((width - 6) / (displaySymbol.length * 0.58)));
  }
  const canFitSymbol = (isLarge || isMedium) && (displaySymbol.length * (symbolFontSize * 0.58) <= width - 4);

  return (
    <g
      onClick={() => symbol && onStockClick && onStockClick(symbol)}
      style={{ cursor: "pointer" }}
    >
      <rect
        x={x}
        y={y}
        width={width}
        height={height}
        rx="6"
        fill={fill}
        stroke="#0a1220"
        strokeWidth="2.5"
      />
      {canFitSymbol && isLarge && (
        <>
          <text
            x={x + width / 2}
            y={y + height / 2 - 7}
            textAnchor="middle"
            fill="white"
            fontWeight="800"
            fontSize={symbolFontSize}
            fontFamily="Manrope, sans-serif"
            style={{ pointerEvents: "none" }}
          >
            {displaySymbol}
          </text>
          <text
            x={x + width / 2}
            y={y + height / 2 + 11}
            textAnchor="middle"
            fill="rgba(255, 255, 255, 0.92)"
            fontWeight="600"
            fontSize={Math.min(13, Math.max(9, symbolFontSize - 2))}
            fontFamily="DM Sans, sans-serif"
            style={{ pointerEvents: "none" }}
          >
            {formatPercent(change)}
          </text>
        </>
      )}
      {canFitSymbol && isMedium && (
        <text
          x={x + width / 2}
          y={y + height / 2 + 4}
          textAnchor="middle"
          fill="white"
          fontWeight="800"
          fontSize={symbolFontSize}
          fontFamily="Manrope, sans-serif"
          style={{ pointerEvents: "none" }}
        >
          {displaySymbol}
        </text>
      )}
    </g>
  );
}

export default function MarketHeatmap({ stocks }) {
  const navigate = useNavigate();
  const data = stocks.filter((s) => Number(s.market_cap) > 0).map((s) => ({ ...s, size: Number(s.market_cap) }));
  const handleStockClick = (symbol) => {
    if (!symbol) return;
    navigate(`/stocks/${symbol}`);
  };
  return (
    <div className="heatmap">
      <ResponsiveContainer width="100%" height="100%">
        <Treemap
          data={data}
          dataKey="size"
          nameKey="symbol"
          content={<HeatmapCell onStockClick={handleStockClick} />}
        >
          <Tooltip content={<HeatmapTooltip />} />
        </Treemap>
      </ResponsiveContainer>
    </div>
  );
}
