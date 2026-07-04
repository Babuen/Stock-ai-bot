import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";
import MarketMovers from "../components/MarketMovers";
import StockCard from "../components/StockCard";
import Watchlist from "../components/Watchlist";
import useWatchlist from "../hooks/useWatchlist";
import { getErrorMessage, getStocks, normalizeSymbol } from "../services/stockService";

export default function DashboardPage() {
  const [stocks, setStocks] = useState([]); const [query, setQuery] = useState(""); const [loading, setLoading] = useState(true); const [error, setError] = useState("");
  const navigate = useNavigate(); const watchlist = useWatchlist();
  const load = useCallback(async () => { setLoading(true); setError(""); try { setStocks(await getStocks()); } catch (err) { setError(getErrorMessage(err)); } finally { setLoading(false); } }, []);
  useEffect(() => { void Promise.resolve().then(load); }, [load]);
  const search = (e) => { e.preventDefault(); if (query.trim()) navigate(`/stocks/${normalizeSymbol(query)}`); };
  return <><section className="hero"><div><span className="eyebrow">INDIAN EQUITIES · LIVE OVERVIEW</span><h1>The market, made clear.</h1><p>Track momentum, explore fundamentals, and turn data into better-informed decisions.</p></div><form className="search" onSubmit={search}><span>⌕</span><input value={query} onChange={(e) => setQuery(e.target.value.toUpperCase())} placeholder="Search symbol, e.g. INFY" aria-label="Stock symbol" /><button>Search</button></form></section>{loading ? <LoadingSpinner /> : error ? <ErrorMessage message={error} onRetry={load} /> : <><MarketMovers stocks={stocks} /><Watchlist symbols={watchlist.symbols} onRemove={watchlist.toggle} /><div className="dashboard-heading"><div><span className="eyebrow">MARKET SNAPSHOT</span><h2>All stocks</h2></div><span className="stock-count">{stocks.length} companies</span></div><div className="stock-grid">{stocks.map((stock) => <StockCard key={stock.symbol} stock={stock} watched={watchlist.contains(stock.symbol)} onToggleWatch={watchlist.toggle} />)}</div></>}</>;
}
