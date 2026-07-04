import { useCallback, useEffect, useState } from "react";
import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";
import MarketHeatmap from "../components/MarketHeatmap";
import { getErrorMessage, getStocks } from "../services/stockService";

export default function HeatmapPage() {
  const [stocks, setStocks] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState("");
  const load = useCallback(async () => { setLoading(true); try { setStocks(await getStocks()); setError(""); } catch (err) { setError(getErrorMessage(err)); } finally { setLoading(false); } }, []);
  useEffect(() => { void Promise.resolve().then(load); }, [load]);
  return <><div className="page-heading"><span className="eyebrow">MARKET VISUALIZATION</span><h1>Market heatmap</h1><p>Tile size reflects market capitalization. Color reflects today’s price movement.</p></div>{loading ? <LoadingSpinner /> : error ? <ErrorMessage message={error} onRetry={load} /> : <section className="panel heatmap-panel"><div className="heatmap-legend"><span><i className="gain-dot" />Gaining</span><span><i className="loss-dot" />Declining</span></div><MarketHeatmap stocks={stocks} /></section>}</>;
}
