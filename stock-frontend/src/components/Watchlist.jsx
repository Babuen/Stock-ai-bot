import { useNavigate } from "react-router-dom";

export default function Watchlist({ symbols, onRemove }) {
  const navigate = useNavigate();
  return <section className="panel watchlist"><div className="section-title"><span className="watch-icon">★</span><div><h2>Watchlist</h2><p>{symbols.length} saved {symbols.length === 1 ? "stock" : "stocks"}</p></div></div>{symbols.length ? <div className="watch-chips">{symbols.map((symbol) => <button key={symbol} className="watch-chip" onClick={() => navigate(`/stocks/${symbol}`)}>{symbol}<span onClick={(e) => { e.stopPropagation(); onRemove(symbol); }} aria-label={`Remove ${symbol}`}>×</span></button>)}</div> : <p className="empty-copy">Star a stock card to keep it close.</p>}</section>;
}
