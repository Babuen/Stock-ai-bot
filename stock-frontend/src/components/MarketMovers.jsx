import { formatPercent } from "../utils/formatters";

function MoversList({ title, stocks, type }) {
  return <section className="panel movers"><div className="section-title"><span className={`trend-icon ${type}`}>{type === "gain" ? "↗" : "↘"}</span><div><h2>{title}</h2><p>Today’s strongest {type === "gain" ? "performers" : "declines"}</p></div></div><ol>{stocks.map((stock) => <li key={stock.symbol}><span className="rank">{stocks.indexOf(stock) + 1}</span><span className="mover-name"><strong>{stock.symbol}</strong><small>{stock.name}</small></span><span className={type === "gain" ? "positive" : "negative"}>{formatPercent(stock.change_percent)}</span></li>)}</ol></section>;
}

export default function MarketMovers({ stocks }) {
  const sorted = [...stocks].sort((a, b) => Number(b.change_percent) - Number(a.change_percent));
  const gainers = sorted.filter((s) => Number(s.change_percent) > 0).slice(0, 3);
  const losers = [...sorted].reverse().filter((s) => Number(s.change_percent) < 0).slice(0, 3);
  return <div className="movers-grid"><MoversList title="Top Gainers" stocks={gainers} type="gain" /><MoversList title="Top Losers" stocks={losers} type="loss" /></div>;
}
