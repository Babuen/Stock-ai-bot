import { useCallback, useEffect, useMemo, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import ErrorMessage from "../components/ErrorMessage";
import LoadingSpinner from "../components/LoadingSpinner";
import MarketHeatmap from "../components/MarketHeatmap";
import { getErrorMessage, getStocks } from "../services/stockService";
import { formatPercent } from "../utils/formatters";

const SECTORS = [
  "All",
  "Banking",
  "IT",
  "Auto",
  "Pharma",
  "FMCG",
  "Energy",
  "Metals",
  "Healthcare",
  "Real Estate",
  "Power",
  "Telecom",
  "Others",
];

function getStockSector(stock) {
  const sec = (stock.sector || "").toLowerCase();
  const name = `${stock.symbol} ${stock.name || ""}`.toLowerCase();

  if (sec.includes("bank") || sec.includes("financial") || name.includes("bank") || name.includes("finance") || name.includes("finserv") || name.includes("hdfc") || name.includes("icici") || name.includes("sbi") || name.includes("kotak") || name.includes("axis") || name.includes("bajfin") || name.includes("cholafin") || name.includes("muthoot") || name.includes("shriram")) {
    return "Banking";
  }
  if (sec.includes("information technology") || sec.includes("it") || sec.includes("tech") || sec.includes("software") || name.includes("infy") || name.includes("tcs") || name.includes("wipro") || name.includes("hcl") || name.includes("techm") || name.includes("ltim") || name.includes("coforge") || name.includes("mphasis") || name.includes("persistent") || name.includes("cyient") || name.includes("tataelxsi")) {
    return "IT";
  }
  if (sec.includes("auto") || sec.includes("motor") || sec.includes("vehicle") || name.includes("auto") || name.includes("motor") || name.includes("maruti") || name.includes("tatamotors") || name.includes("m&m") || name.includes("heromotoco") || name.includes("eicher") || name.includes("bajaj-auto") || name.includes("ashokley") || name.includes("tvsmotor") || name.includes("bharatforg") || name.includes("bosch") || name.includes("tyre") || name.includes("mrf")) {
    return "Auto";
  }
  if (sec.includes("pharma") || sec.includes("drug") || sec.includes("chemical") || name.includes("pharma") || name.includes("sunpharma") || name.includes("cipla") || name.includes("drreddy") || name.includes("lupin") || name.includes("auropharma") || name.includes("divis") || name.includes("biocon") || name.includes("torntpharm") || name.includes("alkem") || name.includes("zydus") || name.includes("glenmark") || name.includes("lab")) {
    return "Pharma";
  }
  if (sec.includes("fast moving consumer") || sec.includes("fmcg") || sec.includes("consumer goods") || sec.includes("consumer durables") || sec.includes("food") || sec.includes("beverage") || name.includes("hindunilvr") || name.includes("itc") || name.includes("nestle") || name.includes("britannia") || name.includes("dabur") || name.includes("marico") || name.includes("godrejcp") || name.includes("colpal") || name.includes("tataconsum") || name.includes("vbl") || name.includes("radico") || name.includes("brew") || name.includes("food")) {
    return "FMCG";
  }
  if (sec.includes("oil") || sec.includes("gas") || sec.includes("fuel") || sec.includes("petroleum") || sec.includes("coal") || sec.includes("energy") || name.includes("reliance") || name.includes("ongc") || name.includes("ioc") || name.includes("bpcl") || name.includes("hpcl") || name.includes("gail") || name.includes("petro") || name.includes("oil") || name.includes("gas") || name.includes("coal") || name.includes("adanigreen") || name.includes("adaniensol")) {
    return "Energy";
  }
  if (sec.includes("metal") || sec.includes("mining") || sec.includes("steel") || sec.includes("aluminium") || sec.includes("copper") || sec.includes("zinc") || name.includes("tatasteel") || name.includes("hindalco") || name.includes("jswsteel") || name.includes("vedl") || name.includes("coalindia") || name.includes("nmdc") || name.includes("sail") || name.includes("jindal") || name.includes("nationalum") || name.includes("hindzinc") || name.includes("steel") || name.includes("metal") || name.includes("mining")) {
    return "Metals";
  }
  if (sec.includes("healthcare") || sec.includes("hospital") || sec.includes("medical") || sec.includes("diagnostic") || name.includes("apollohosp") || name.includes("maxhealth") || name.includes("fortis") || name.includes("metropolis") || name.includes("drlal") || name.includes("syngene") || name.includes("hosp") || name.includes("health") || name.includes("clinic")) {
    return "Healthcare";
  }
  if (sec.includes("real estate") || sec.includes("realty") || sec.includes("construction") || sec.includes("cement") || sec.includes("materials") || name.includes("dlf") || name.includes("godrejprop") || name.includes("oberoirlty") || name.includes("lodha") || name.includes("prestige") || name.includes("phoenixltd") || name.includes("brigade") || name.includes("realty") || name.includes("estate") || name.includes("infra") || name.includes("cement") || name.includes("ultracemco") || name.includes("grasim") || name.includes("shreecem") || name.includes("acc") || name.includes("ambujacem")) {
    return "Real Estate";
  }
  if (sec.includes("power") || sec.includes("electricity") || sec.includes("utility") || sec.includes("transmission") || name.includes("ntpc") || name.includes("powergrid") || name.includes("tatapower") || name.includes("adanipower") || name.includes("jswenergy") || name.includes("nhpc") || name.includes("sjvn") || name.includes("torntpower") || name.includes("power") || name.includes("grid") || name.includes("bhel")) {
    return "Power";
  }
  if (sec.includes("telecom") || sec.includes("communication") || sec.includes("media") || sec.includes("broadcasting") || name.includes("bhartiartl") || name.includes("idea") || name.includes("indertowers") || name.includes("tatacomm") || name.includes("mtnl") || name.includes("tejasnet") || name.includes("telecom") || name.includes("comm") || name.includes("network") || name.includes("media") || name.includes("zeel") || name.includes("suntv")) {
    return "Telecom";
  }
  return "Others";
}

export default function HeatmapPage() {
  const [stocks, setStocks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedSector, setSelectedSector] = useState("All");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setStocks(await getStocks());
      setError("");
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void Promise.resolve().then(load);
  }, [load]);

  const filteredStocks = useMemo(() => {
    if (selectedSector === "All") return stocks;
    return stocks.filter((s) => getStockSector(s) === selectedSector);
  }, [stocks, selectedSector]);

  const analytics = useMemo(() => {
    if (!filteredStocks.length) return null;
    let sumChange = 0;
    let topGainer = filteredStocks[0];
    let topLoser = filteredStocks[0];

    filteredStocks.forEach((s) => {
      const chg = Number(s.change_percent ?? 0);
      sumChange += chg;
      if (chg > Number(topGainer.change_percent ?? -Infinity)) topGainer = s;
      if (chg < Number(topLoser.change_percent ?? Infinity)) topLoser = s;
    });

    const avgChange = sumChange / filteredStocks.length;
    return {
      total: stocks.length,
      visible: filteredStocks.length,
      avgChange,
      topGainer,
      topLoser,
    };
  }, [stocks.length, filteredStocks]);

  return (
    <div className="heatmap-page-wrapper">
      <div className="heatmap-header-bar">
        <div className="heatmap-title-area">
          <h1>Market Heatmap</h1>
          <span className="heatmap-subtitle-badge">Size: Market Cap · Color: Today’s Change</span>
        </div>
        <div className="heatmap-controls-area">
          <div className="heatmap-legend">
            <span><i className="gain-dot" />Gaining</span>
            <span><i className="loss-dot" />Declining</span>
          </div>
          {!loading && !error && (
            <span className="heatmap-stock-count">{stocks.length} equities</span>
          )}
        </div>
      </div>

      {!loading && !error && (
        <>
          <div className="sector-chips-container">
            <div className="sector-chips-scroll">
              {SECTORS.map((sec) => {
                const count = sec === "All" ? stocks.length : stocks.filter((s) => getStockSector(s) === sec).length;
                const isActive = selectedSector === sec;
                return (
                  <button
                    key={sec}
                    type="button"
                    className={`sector-chip-btn ${isActive ? "active" : ""}`}
                    onClick={() => setSelectedSector(sec)}
                  >
                    <span>{sec}</span>
                    <small className="chip-count">{count}</small>
                  </button>
                );
              })}
            </div>
          </div>

          {analytics && (
            <div className="heatmap-analytics-grid">
              <div className="analytics-card">
                <span className="analytics-label">Total Companies</span>
                <strong className="analytics-val">{analytics.total}</strong>
              </div>
              <div className="analytics-card">
                <span className="analytics-label">Visible Companies</span>
                <strong className="analytics-val">{analytics.visible}</strong>
                <small className="analytics-sub">{selectedSector}</small>
              </div>
              <div className="analytics-card">
                <span className="analytics-label">Average Change</span>
                <strong className={`analytics-val ${analytics.avgChange >= 0 ? "positive" : "negative"}`}>
                  {analytics.avgChange >= 0 ? "↗ " : "↘ "}
                  {formatPercent(analytics.avgChange)}
                </strong>
              </div>
              <div className="analytics-card">
                <span className="analytics-label">Top Gainer</span>
                <strong className="analytics-val positive">
                  {analytics.topGainer ? `${analytics.topGainer.symbol.replace(/\.(NS|BO)$/i, "")}` : "—"}
                </strong>
                <small className="analytics-sub positive">
                  {analytics.topGainer ? formatPercent(analytics.topGainer.change_percent) : ""}
                </small>
              </div>
              <div className="analytics-card">
                <span className="analytics-label">Top Loser</span>
                <strong className="analytics-val negative">
                  {analytics.topLoser ? `${analytics.topLoser.symbol.replace(/\.(NS|BO)$/i, "")}` : "—"}
                </strong>
                <small className="analytics-sub negative">
                  {analytics.topLoser ? formatPercent(analytics.topLoser.change_percent) : ""}
                </small>
              </div>
            </div>
          )}
        </>
      )}

      {loading ? (
        <LoadingSpinner />
      ) : error ? (
        <ErrorMessage message={error} onRetry={load} />
      ) : (
        <AnimatePresence mode="wait">
          <motion.section
            key={selectedSector}
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -12 }}
            transition={{ duration: 0.22, ease: "easeInOut" }}
            className="heatmap-panel-full"
          >
            {filteredStocks.length > 0 ? (
              <MarketHeatmap stocks={filteredStocks} />
            ) : (
              <div className="heatmap-empty-state">
                <p>No companies found in the <strong>{selectedSector}</strong> sector.</p>
                <button className="button secondary" onClick={() => setSelectedSector("All")}>
                  Reset to All Companies
                </button>
              </div>
            )}
          </motion.section>
        </AnimatePresence>
      )}
    </div>
  );
}
