import logging
import json
from .services import get_stock_data, get_multiple_stocks, StockDataError
from .intent_engine import (
    SINGLE_STOCK_ANALYSIS,
    STOCK_COMPARISON,
    MARKET_RANKINGS,
    SECTOR_ANALYSIS,
    INVESTMENT_ANALYSIS,
    RECOMMENDATION_ENGINE,
    MARKET_CAP_CATEGORY,
    MARKET_SUMMARY,
    EDUCATIONAL_FINANCE,
    detect_sector_in_message,
    SECTORS
)

logger = logging.getLogger(__name__)

def _match_stock_to_sector(stock_dict, target_sector):
    """Helper to match a stock dictionary to a sector string accurately."""
    sec = (stock_dict.get("sector") or "").lower()
    name = f"{stock_dict.get('symbol')} {stock_dict.get('name') or ''}".lower()
    t_sec = target_sector.lower()

    if t_sec == "banking":
        return "bank" in sec or "financial" in sec or any(w in name for w in ["bank", "finance", "finserv", "hdfc", "icici", "sbi", "kotak", "axis", "bajfin", "cholafin"])
    if t_sec == "it":
        return "information technology" in sec or "it" in sec or "tech" in sec or "software" in sec or any(w in name for w in ["infy", "tcs", "wipro", "hcl", "techm", "ltim", "coforge", "mphasis", "persistent"])
    if t_sec == "auto":
        return "auto" in sec or "motor" in sec or "vehicle" in sec or any(w in name for w in ["maruti", "tatamotors", "m&m", "heromotoco", "eicher", "bajaj-auto", "ashokley", "tvsmotor", "bharatforg", "tyre", "mrf"])
    if t_sec == "pharma":
        return "pharma" in sec or "drug" in sec or "chemical" in sec or any(w in name for w in ["sunpharma", "cipla", "drreddy", "lupin", "auropharma", "divis", "biocon", "torntpharm", "alkem", "zydus", "glenmark"])
    if t_sec == "fmcg":
        return "fast moving consumer" in sec or "fmcg" in sec or "consumer goods" in sec or "food" in sec or "beverage" in sec or any(w in name for w in ["hindunilvr", "itc", "nestle", "britannia", "dabur", "marico", "godrejcp", "colpal", "tataconsum", "vbl", "radico"])
    if t_sec == "energy":
        return "oil" in sec or "gas" in sec or "fuel" in sec or "petroleum" in sec or "coal" in sec or "energy" in sec or any(w in name for w in ["reliance", "ongc", "ioc", "bpcl", "hpcl", "gail", "petro", "adanigreen", "adaniensol", "coalindia"])
    if t_sec == "metals":
        return "metal" in sec or "mining" in sec or "steel" in sec or "aluminium" in sec or "copper" in sec or "zinc" in sec or any(w in name for w in ["tatasteel", "hindalco", "jswsteel", "vedl", "nmdc", "sail", "jindal", "nationalum", "hindzinc"])
    if t_sec == "healthcare":
        return "healthcare" in sec or "hospital" in sec or "medical" in sec or "diagnostic" in sec or any(w in name for w in ["apollohosp", "maxhealth", "fortis", "metropolis", "drlal", "syngene"])
    if t_sec == "real estate":
        return "real estate" in sec or "realty" in sec or "construction" in sec or "cement" in sec or any(w in name for w in ["dlf", "godrejprop", "oberoirlty", "lodha", "prestige", "phoenixltd", "brigade", "ultracemco", "grasim", "shreecem", "acc", "ambujacem"])
    if t_sec == "power":
        return "power" in sec or "electricity" in sec or "utility" in sec or "transmission" in sec or any(w in name for w in ["ntpc", "powergrid", "tatapower", "adanipower", "jswenergy", "nhpc", "sjvn", "torntpower", "bhel"])
    if t_sec == "telecom":
        return "telecom" in sec or "communication" in sec or "media" in sec or "broadcasting" in sec or any(w in name for w in ["bhartiartl", "idea", "indertowers", "tatacomm", "mtnl", "zeel", "suntv"])
    return t_sec in sec or t_sec in name

def execute_backend_analysis(intent, params, detected_stocks):
    """
    Performs all database queries, filtering, sorting, ranking, aggregation,
    and numerical calculations on the backend. Gemini NEVER computes rankings.
    """
    logger.info("Executing backend analysis for intent: %s with params: %s", intent, params)

    if intent == SINGLE_STOCK_ANALYSIS:
        symbol = params.get("symbol")
        if not symbol and detected_stocks:
            symbol = detected_stocks[0].symbol
        if not symbol:
            return {"error": "No stock symbol detected for analysis."}

        try:
            stock_data = get_stock_data(symbol)
            pe = stock_data.get("pe_ratio")
            mc = stock_data.get("market_cap")
            dy = stock_data.get("dividend_yield")
            
            val_status = "Unknown / N/A"
            if pe is not None:
                if pe < 15: val_status = "Attractively Valued (Low PE)"
                elif pe <= 30: val_status = "Fairly Valued (Moderate PE)"
                else: val_status = "Premium Valuation (High PE)"

            return {
                "intent": SINGLE_STOCK_ANALYSIS,
                "stock": stock_data,
                "metrics_summary": {
                    "valuation_status": val_status,
                    "market_cap_cr": f"₹{mc:,.0f} Cr" if mc else "N/A",
                    "pe_ratio": pe if pe else "N/A",
                    "dividend_yield": f"{dy}%" if dy else "N/A"
                }
            }
        except Exception as exc:
            logger.error("Error fetching single stock analysis for %s: %s", symbol, exc)
            return {"error": f"Could not retrieve data for {symbol}."}

    elif intent == STOCK_COMPARISON:
        symbols = params.get("symbols", [])
        if len(symbols) < 2 and len(detected_stocks) >= 2:
            symbols = [s.symbol for s in detected_stocks[:4]]
        if len(symbols) < 2:
            return {"error": "At least two stocks are required for comparison."}

        stocks_data = []
        for sym in symbols:
            try:
                stocks_data.append(get_stock_data(sym))
            except Exception as exc:
                logger.warning("Could not fetch comparison data for %s: %s", sym, exc)

        if len(stocks_data) < 2:
            return {"error": "Could not retrieve sufficient stock data for comparison."}

        valid_pe = [s for s in stocks_data if s.get("pe_ratio") is not None and s.get("pe_ratio") > 0]
        winner_pe = min(valid_pe, key=lambda x: x["pe_ratio"]) if valid_pe else None

        valid_mc = [s for s in stocks_data if s.get("market_cap") is not None]
        winner_mc = max(valid_mc, key=lambda x: x["market_cap"]) if valid_mc else None

        winner_change = max(stocks_data, key=lambda x: (x.get("change_percent") or -999))

        return {
            "intent": STOCK_COMPARISON,
            "stocks": stocks_data,
            "backend_verdict": {
                "lowest_pe_valuation_winner": f"{winner_pe['symbol']} ({winner_pe['pe_ratio']})" if winner_pe else "N/A",
                "largest_market_cap_winner": f"{winner_mc['symbol']} (₹{winner_mc['market_cap']:,.0f} Cr)" if winner_mc else "N/A",
                "strongest_momentum_today": f"{winner_change['symbol']} ({winner_change['change_percent']:+,.2f}%)"
            }
        }

    elif intent == RECOMMENDATION_ENGINE:
        # TASK 4: Quantitative Recommendation Engine
        n = params.get("n", 5)
        all_stocks = get_multiple_stocks()
        if not all_stocks:
            return {"error": "Market dataset is temporarily unavailable."}

        active_list = [s for s in all_stocks if s.get("price") is not None and (s.get("market_cap") or 0) >= 3000]

        scored_candidates = []
        for s in active_list:
            score = 0
            pe = s.get("pe_ratio")
            mc = s.get("market_cap") or 0
            chg = s.get("change_percent") or 0
            dy = s.get("dividend_yield") or 0

            # Valuation scoring
            if pe and 0 < pe <= 25: score += 25
            elif pe and 25 < pe <= 40: score += 15
            elif pe and pe > 60: score -= 15

            # Size & Stability scoring
            if mc >= 50000: score += 25
            elif mc >= 15000: score += 15
            elif mc >= 5000: score += 10

            # Momentum scoring
            if chg > 1.0: score += 20
            elif chg > 0: score += 10
            elif chg < -2.0: score -= 10

            # Dividend scoring
            if dy >= 1.5: score += 15
            elif dy >= 0.5: score += 5

            s_copy = dict(s)
            s_copy["composite_score"] = score
            scored_candidates.append(s_copy)

        scored_candidates.sort(key=lambda x: x["composite_score"], reverse=True)
        top_candidates = scored_candidates[:n]

        return {
            "intent": RECOMMENDATION_ENGINE,
            "screening_criteria": "Multi-factor quantitative model evaluating Valuation (PE), Market Cap stability, Momentum, and Dividend Yield.",
            "recommended_count": len(top_candidates),
            "candidates": top_candidates
        }

    elif intent == MARKET_CAP_CATEGORY:
        category = params.get("category", "large")
        n = params.get("n", 5)
        all_stocks = get_multiple_stocks()
        active_list = [s for s in all_stocks if s.get("price") is not None and s.get("market_cap") is not None]

        filtered = []
        cat_label = ""
        if category == "large":
            filtered = [s for s in active_list if s["market_cap"] >= 20000]
            filtered.sort(key=lambda x: x["market_cap"], reverse=True)
            cat_label = "Large Cap Companies (Market Cap >= ₹20,000 Cr)"
        elif category == "mid":
            filtered = [s for s in active_list if 5000 <= s["market_cap"] < 20000]
            filtered.sort(key=lambda x: x["market_cap"], reverse=True)
            cat_label = "Mid Cap Companies (₹5,000 Cr <= Market Cap < ₹20,000 Cr)"
        else: # small
            filtered = [s for s in active_list if 0 < s["market_cap"] < 5000]
            filtered.sort(key=lambda x: (x.get("change_percent") or 0), reverse=True)
            cat_label = "Small Cap Companies (Market Cap < ₹5,000 Cr)"

        return {
            "intent": MARKET_CAP_CATEGORY,
            "category_label": cat_label,
            "count": len(filtered[:n]),
            "companies": filtered[:n]
        }

    elif intent == MARKET_RANKINGS:
        n = params.get("n", 5)
        metric = params.get("metric", "market_cap")
        all_stocks = get_multiple_stocks()
        if not all_stocks:
            return {"error": "Market dataset is temporarily unavailable."}

        active_list = [s for s in all_stocks if s.get("price") is not None]

        sorted_list = []
        metric_label = ""
        if metric == "gainers":
            sorted_list = sorted(active_list, key=lambda x: (x.get("change_percent") or -999), reverse=True)
            metric_label = "Today's Gain %"
        elif metric == "losers":
            sorted_list = sorted(active_list, key=lambda x: (x.get("change_percent") or 999))
            metric_label = "Today's Loss %"
        elif metric in ["pe", "pe_lowest"]:
            valid = [s for s in active_list if s.get("pe_ratio") is not None and s.get("pe_ratio") > 0]
            sorted_list = sorted(valid, key=lambda x: x["pe_ratio"])
            metric_label = "P/E Ratio (Lowest First)"
        elif metric == "pe_highest":
            valid = [s for s in active_list if s.get("pe_ratio") is not None and s.get("pe_ratio") > 0]
            sorted_list = sorted(valid, key=lambda x: x["pe_ratio"], reverse=True)
            metric_label = "P/E Ratio (Highest First)"
        elif metric in ["dividend", "dividend_highest"]:
            sorted_list = sorted(active_list, key=lambda x: (x.get("dividend_yield") or -1), reverse=True)
            metric_label = "Dividend Yield %"
        elif metric == "dividend_lowest":
            valid = [s for s in active_list if s.get("dividend_yield") is not None and s.get("dividend_yield") >= 0]
            sorted_list = sorted(valid, key=lambda x: x["dividend_yield"])
            metric_label = "Dividend Yield % (Lowest First)"
        elif metric == "low_market_cap":
            valid = [s for s in active_list if s.get("market_cap") is not None and s.get("market_cap") > 0]
            sorted_list = sorted(valid, key=lambda x: x["market_cap"])
            metric_label = "Market Cap (₹ Cr - Lowest First)"
        else: # market_cap
            valid = [s for s in active_list if s.get("market_cap") is not None]
            sorted_list = sorted(valid, key=lambda x: x["market_cap"], reverse=True)
            metric_label = "Market Cap (₹ Cr)"

        top_n = sorted_list[:n]
        ranking_result = []
        for idx, s in enumerate(top_n, 1):
            val_str = ""
            if metric in ["gainers", "losers"]: val_str = f"{s.get('change_percent', 0):+,.2f}%"
            elif metric in ["pe", "pe_lowest", "pe_highest"]: val_str = f"{s.get('pe_ratio')}"
            elif metric in ["dividend", "dividend_highest", "dividend_lowest"]: val_str = f"{s.get('dividend_yield', 0)}%"
            else: val_str = f"₹{s.get('market_cap', 0):,.0f} Cr"

            ranking_result.append({
                "rank": idx,
                "symbol": s.get("symbol"),
                "name": s.get("name"),
                "price": f"₹{s.get('price'):,.2f}",
                "metric_name": metric_label,
                "metric_value": val_str,
                "change_today": f"{s.get('change_percent', 0):+,.2f}%"
            })

        return {
            "intent": MARKET_RANKINGS,
            "ranking_type": metric.upper(),
            "count": len(ranking_result),
            "rankings": ranking_result
        }

    elif intent == SECTOR_ANALYSIS:
        target_sector = params.get("sector")
        n = params.get("n", 5)
        sort_by = params.get("sort_by", "gainers")
        all_stocks = get_multiple_stocks()

        if target_sector:
            sector_stocks = [s for s in all_stocks if _match_stock_to_sector(s, target_sector)]
            if not sector_stocks:
                return {"error": f"No active companies found in the {target_sector} sector."}

            reverse_sort = (sort_by != "losers")
            sorted_sec = sorted(sector_stocks, key=lambda x: (x.get("change_percent") or (0 if reverse_sort else 0)), reverse=reverse_sort)
            top_sec = sorted_sec[:n]

            chgs = [s.get("change_percent") or 0 for s in sector_stocks]
            avg_chg = sum(chgs) / len(chgs) if chgs else 0.0
            pes = [s.get("pe_ratio") for s in sector_stocks if s.get("pe_ratio") and s.get("pe_ratio") > 0]
            avg_pe = sum(pes) / len(pes) if pes else 0.0

            return {
                "intent": SECTOR_ANALYSIS,
                "sector": target_sector,
                "sector_summary": {
                    "total_companies": len(sector_stocks),
                    "average_change_today": f"{avg_chg:+,.2f}%",
                    "average_pe_ratio": f"{avg_pe:.2f}" if avg_pe else "N/A"
                },
                "top_companies": top_sec
            }
        else:
            sector_groups = {}
            for s in all_stocks:
                sec_name = s.get("sector") or "Others"
                if sec_name not in sector_groups:
                    sector_groups[sec_name] = []
                sector_groups[sec_name].append(s)

            sector_ranks = []
            for sec_name, stks in sector_groups.items():
                if len(stks) < 3 and sec_name == "Others": continue
                chgs = [s.get("change_percent") or 0 for s in stks]
                avg_chg = sum(chgs) / len(chgs) if chgs else 0.0
                best_stk = max(stks, key=lambda x: (x.get("change_percent") or -999))
                sector_ranks.append({
                    "sector": sec_name,
                    "company_count": len(stks),
                    "avg_change_percent": round(avg_chg, 2),
                    "top_stock": f"{best_stk.get('symbol')} ({best_stk.get('change_percent'):+,.2f}%)"
                })

            reverse_sort = (sort_by != "losers")
            sector_ranks.sort(key=lambda x: x["avg_change_percent"], reverse=reverse_sort)
            return {
                "intent": SECTOR_ANALYSIS,
                "ranking_order": "Strongest to Weakest" if reverse_sort else "Weakest to Strongest",
                "macro_sector_ranking": sector_ranks
            }

    elif intent == INVESTMENT_ANALYSIS:
        strategy = params.get("strategy", "value")
        n = params.get("n", 5)
        all_stocks = get_multiple_stocks()
        active_list = [s for s in all_stocks if s.get("price") is not None]

        candidates = []
        strategy_desc = ""
        if strategy in ["value", "undervalued"]:
            valid = [s for s in active_list if s.get("pe_ratio") and 0 < s["pe_ratio"] <= 20 and (s.get("market_cap") or 0) >= 5000]
            candidates = sorted(valid, key=lambda x: x["pe_ratio"])[:n]
            strategy_desc = "Undervalued / Value Candidates (0 < PE <= 20, Market Cap >= ₹5,000 Cr)"
        elif strategy == "overvalued":
            valid = [s for s in active_list if s.get("pe_ratio") and s["pe_ratio"] > 50]
            candidates = sorted(valid, key=lambda x: x["pe_ratio"], reverse=True)[:n]
            strategy_desc = "Overvalued / High-PE Candidates (PE > 50)"
        elif strategy == "growth":
            valid = [s for s in active_list if (s.get("change_percent") or 0) > 1.0 and (s.get("pe_ratio") or 0) <= 55]
            candidates = sorted(valid, key=lambda x: (x.get("change_percent") or 0), reverse=True)[:n]
            strategy_desc = "High-Momentum Growth Candidates (Change > +1.0%, PE <= 55)"
        elif strategy == "short_term":
            valid = [s for s in active_list if (s.get("change_percent") or 0) > 1.5]
            candidates = sorted(valid, key=lambda x: (x.get("change_percent") or 0), reverse=True)[:n]
            strategy_desc = "Short-Term / Momentum Trade Candidates (Strong Intraday Gain > +1.5%)"
        else: # long_term / bluechip
            valid = [s for s in active_list if (s.get("market_cap") or 0) >= 50000 and s.get("pe_ratio") and 0 < s["pe_ratio"] <= 40]
            candidates = sorted(valid, key=lambda x: x["market_cap"], reverse=True)[:n]
            strategy_desc = "Mega-Cap Long-Term Bluechip Candidates (Market Cap >= ₹50,000 Cr, Stable PE)"

        return {
            "intent": INVESTMENT_ANALYSIS,
            "strategy": strategy.upper(),
            "strategy_criteria": strategy_desc,
            "candidate_count": len(candidates),
            "candidates": candidates
        }

    elif intent == MARKET_SUMMARY:
        all_stocks = get_multiple_stocks()
        if not all_stocks:
            return {"error": "Market dataset is temporarily unavailable."}

        total_cnt = len(all_stocks)
        advances = [s for s in all_stocks if (s.get("change_percent") or 0) >= 0]
        declines = [s for s in all_stocks if (s.get("change_percent") or 0) < 0]
        
        chgs = [s.get("change_percent") or 0 for s in all_stocks]
        avg_market_change = sum(chgs) / len(chgs) if chgs else 0.0

        top_gainers = sorted(all_stocks, key=lambda x: (x.get("change_percent") or -999), reverse=True)[:3]
        top_losers = sorted(all_stocks, key=lambda x: (x.get("change_percent") or 999))[:3]

        sec_chgs = {}
        for s in all_stocks:
            sec = s.get("sector") or "Others"
            if sec not in sec_chgs: sec_chgs[sec] = []
            sec_chgs[sec].append(s.get("change_percent") or 0)
        
        best_sec = "N/A"
        best_sec_val = -999.0
        for sec, val_list in sec_chgs.items():
            if len(val_list) >= 3 and sec != "Others":
                avg = sum(val_list) / len(val_list)
                if avg > best_sec_val:
                    best_sec_val = avg
                    best_sec = f"{sec} ({avg:+,.2f}%)"

        return {
            "intent": MARKET_SUMMARY,
            "macro_snapshot": {
                "total_companies_analyzed": total_cnt,
                "market_breadth": f"{len(advances)} Advances / {len(declines)} Declines",
                "advance_decline_ratio": f"{len(advances)/max(1, len(declines)):.2f}:1",
                "average_market_move": f"{avg_market_change:+,.2f}%",
                "leading_sector_today": best_sec,
                "top_3_market_gainers": [f"{s['symbol']} ({s.get('change_percent'):+,.2f}%)" for s in top_gainers],
                "top_3_market_losers": [f"{s['symbol']} ({s.get('change_percent'):+,.2f}%)" for s in top_losers]
            }
        }

    elif intent == EDUCATIONAL_FINANCE:
        example_stocks = []
        all_stocks = get_multiple_stocks()
        for sym in ["TCS.NS", "RELIANCE.NS", "HDFCBANK.NS", "INFY.NS"]:
            match = next((s for s in all_stocks if s.get("symbol") == sym), None)
            if match:
                example_stocks.append(match)
                if len(example_stocks) >= 2: break
        if not example_stocks and all_stocks:
            example_stocks = all_stocks[:2]

        return {
            "intent": EDUCATIONAL_FINANCE,
            "live_examples_for_illustration": example_stocks
        }

    return {"error": "Unknown intent."}
