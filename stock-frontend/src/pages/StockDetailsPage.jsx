import { useCallback, useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import AIAnalysisPanel from "../components/AIAnalysisPanel";
import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";
import PriceHistoryChart from "../components/PriceHistoryChart";
import useWatchlist from "../hooks/useWatchlist";
import { getErrorMessage, getStockDetails, getStockHistory } from "../services/stockService";
import { formatCurrency, formatMarketCap, formatNumber, formatPercent } from "../utils/formatters";

const periods = { "1mo": "1 Month", "3mo": "3 Months", "6mo": "6 Months", "1y": "1 Year" };
export default function StockDetailsPage() {
  const { symbol } = useParams(); const decoded = decodeURIComponent(symbol); const [stock, setStock] = useState(null); const [history, setHistory] = useState([]); const [period, setPeriod] = useState("1mo"); const [loading, setLoading] = useState(true); const [chartLoading, setChartLoading] = useState(false); const [error, setError] = useState(""); const watchlist = useWatchlist();
  const loadStock = useCallback(async () => { setLoading(true); setError(""); try { setStock(await getStockDetails(decoded)); } catch (err) { setError(getErrorMessage(err)); } finally { setLoading(false); } }, [decoded]);
  useEffect(() => { void Promise.resolve().then(loadStock); }, [loadStock]);
  useEffect(() => { let active = true; Promise.resolve().then(() => { if (active) setChartLoading(true); return getStockHistory(decoded, period); }).then((data) => active && setHistory(data)).catch((err) => active && setError(getErrorMessage(err))).finally(() => active && setChartLoading(false)); return () => { active = false; }; }, [decoded, period]);
  if (loading) return <LoadingSpinner label="Loading stock details…" />; if (error && !stock) return <ErrorMessage message={error} onRetry={loadStock} />;
  const up = Number(stock.change_percent) >= 0;
  return <><section className="detail-hero"><div><span className="symbol-badge">{stock.symbol.slice(0, 1)}</span><div><span className="eyebrow">{stock.symbol}</span><h1>{stock.name}</h1></div></div><button className={`button ${watchlist.contains(stock.symbol) ? "secondary" : ""}`} onClick={() => watchlist.toggle(stock.symbol)}>{watchlist.contains(stock.symbol) ? "★ In watchlist" : "☆ Add to watchlist"}</button></section><section className="metrics-grid"><article><small>Current price</small><strong>{formatCurrency(stock.price)}</strong><span className={up ? "positive" : "negative"}>{formatPercent(stock.change_percent)} today</span></article><article><small>P/E ratio</small><strong>{formatNumber(stock.pe_ratio, 2)}</strong><span>Price to earnings</span></article><article><small>Market cap</small><strong>{formatMarketCap(stock.market_cap)}</strong><span>Total equity value</span></article></section><section className="panel chart-panel"><div className="chart-header"><div><h2>Price history</h2><p>Daily closing price</p></div><div className="period-tabs">{Object.entries(periods).map(([key, label]) => <button className={period === key ? "active" : ""} key={key} onClick={() => setPeriod(key)}>{label}</button>)}</div></div>{chartLoading ? <LoadingSpinner label="Loading price history…" /> : <PriceHistoryChart data={history} />}</section><AIAnalysisPanel symbol={stock.symbol} /></>;
}
