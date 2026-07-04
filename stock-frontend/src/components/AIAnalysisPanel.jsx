import { useState } from "react";
import { analyzeStock, getErrorMessage } from "../services/stockService";

export default function AIAnalysisPanel({ symbol }) {
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  async function runAnalysis() {
    setLoading(true); setError("");
    try { setAnalysis(await analyzeStock(symbol)); } catch (err) { setError(getErrorMessage(err)); } finally { setLoading(false); }
  }
  return <section className="panel ai-panel"><div className="section-title"><span className="ai-icon">✦</span><div><h2>AI stock analysis</h2><p>Fundamentals and trend synthesized by Gemini</p></div><button className="button" onClick={runAnalysis} disabled={loading}>{loading ? "Analyzing…" : analysis ? "Refresh" : "Generate analysis"}</button></div>{error && <p className="inline-error">{error}</p>}{analysis && <div className="analysis-grid"><article><small>Strengths</small><p>{Array.isArray(analysis.strengths) ? analysis.strengths.join(" • ") : analysis.strengths}</p></article><article><small>Risks</small><p>{Array.isArray(analysis.risks) ? analysis.risks.join(" • ") : analysis.risks}</p></article><article><small>Investment outlook</small><p>{analysis.investment_outlook}</p></article><article><small>Sentiment</small><strong className={`sentiment ${String(analysis.sentiment).toLowerCase()}`}>{analysis.sentiment}</strong></article></div>}</section>;
}
