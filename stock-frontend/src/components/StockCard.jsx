import { useNavigate } from "react-router-dom";
import { formatCurrency, formatMarketCap, formatNumber, formatPercent } from "../utils/formatters";

export default function StockCard({ stock, watched, onToggleWatch }) {
  const navigate = useNavigate();
  const up = Number(stock.change_percent) >= 0;
  return (
    <article className="stock-card" role="button" tabIndex="0" onClick={() => navigate(`/stocks/${stock.symbol}`)} onKeyDown={(e) => e.key === "Enter" && navigate(`/stocks/${stock.symbol}`)}>
      <div className="card-heading"><div><h3>{stock.symbol}</h3><p>{stock.name}</p></div><button className={`watch-button ${watched ? "watched" : ""}`} aria-label="Toggle watchlist" onClick={(e) => { e.stopPropagation(); onToggleWatch(stock.symbol); }}>{watched ? "★" : "☆"}</button></div>
      <div className="stock-price">{formatCurrency(stock.price)}</div>
      <div className={`change ${up ? "positive" : "negative"}`}>{up ? "↗" : "↘"} {formatPercent(stock.change_percent)}</div>
      <div className="stock-meta"><span><small>P/E ratio</small>{formatNumber(stock.pe_ratio, 2)}</span><span><small>Market cap</small>{formatMarketCap(stock.market_cap)}</span></div>
    </article>
  );
}
