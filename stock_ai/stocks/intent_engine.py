import re
import logging

logger = logging.getLogger(__name__)

# --- Intent Definition Constants ---
SINGLE_STOCK_ANALYSIS = "SINGLE_STOCK_ANALYSIS"
STOCK_COMPARISON      = "STOCK_COMPARISON"
MARKET_RANKINGS       = "MARKET_RANKINGS"
SECTOR_ANALYSIS       = "SECTOR_ANALYSIS"
INVESTMENT_ANALYSIS   = "INVESTMENT_ANALYSIS"
RECOMMENDATION_ENGINE = "RECOMMENDATION_ENGINE"
MARKET_CAP_CATEGORY   = "MARKET_CAP_CATEGORY"
MARKET_SUMMARY        = "MARKET_SUMMARY"
EDUCATIONAL_FINANCE   = "EDUCATIONAL_FINANCE"

SECTORS = [
    "Banking", "IT", "Auto", "Pharma", "FMCG",
    "Energy", "Metals", "Healthcare", "Real Estate",
    "Power", "Telecom"
]

def extract_top_n(message, default=5, max_n=20):
    """Extracts integer count from query like 'top 10' or 'best 5'."""
    match = re.search(r'\b(?:top|best|first|highest|lowest)\s+(\d+)\b', message.lower())
    if match:
        try:
            val = int(match.group(1))
            return min(max(1, val), max_n)
        except ValueError:
            pass
    return default

def detect_sector_in_message(message):
    """Detects if a specific sector is mentioned in the query."""
    msg_lower = message.lower()
    if "bank" in msg_lower or "financial" in msg_lower or "nifty bank" in msg_lower:
        return "Banking"
    if "it" in msg_lower or "tech" in msg_lower or "software" in msg_lower or "information technology" in msg_lower:
        return "IT"
    if "auto" in msg_lower or "motor" in msg_lower or "vehicle" in msg_lower:
        return "Auto"
    if "pharma" in msg_lower or "drug" in msg_lower or "medicine" in msg_lower or "chemical" in msg_lower:
        return "Pharma"
    if "fmcg" in msg_lower or "consumer" in msg_lower or "food" in msg_lower or "beverage" in msg_lower:
        return "FMCG"
    if "energy" in msg_lower or "oil" in msg_lower or "gas" in msg_lower or "petrol" in msg_lower or "coal" in msg_lower:
        return "Energy"
    if "metal" in msg_lower or "steel" in msg_lower or "mining" in msg_lower or "copper" in msg_lower or "aluminium" in msg_lower:
        return "Metals"
    if "health" in msg_lower or "hospital" in msg_lower or "diagnostic" in msg_lower:
        return "Healthcare"
    if "realty" in msg_lower or "real estate" in msg_lower or "construction" in msg_lower or "cement" in msg_lower:
        return "Real Estate"
    if "power" in msg_lower or "electricity" in msg_lower or "utility" in msg_lower:
        return "Power"
    if "telecom" in msg_lower or "comm" in msg_lower or "media" in msg_lower:
        return "Telecom"
    return None

def normalize_query(message):
    """
    Query Normalizer (TASK 2): Maps various synonymous natural language
    phrasings to standardized tokens to ensure reliable intent classification.
    """
    msg = message.upper().strip()
    # Normalize extra punctuation and spaces
    msg = re.sub(r'[?!.,]', ' ', msg)
    msg = re.sub(r'\s+', ' ', msg).strip()

    # Normalize recommendation synonyms
    msg = re.sub(r'\b(?:WHICH COMPANY SHOULD I BUY|WHICH STOCK SHOULD I BUY|SUGGEST ME A STOCK|SUGGEST A GOOD COMPANY|RECOMMEND A STOCK|GOOD STOCK TO BUY|TOP STOCK TO BUY|WHAT STOCK TO BUY|BEST STOCK TO INVEST TODAY|BEST STOCK TO INVEST|RECOMMENDATION)\b', 'CANONICAL_RECOMMEND_STOCK', msg)
    
    # Normalize gainers/losers synonyms
    msg = re.sub(r'\b(?:HIGHEST GAINERS|STOCKS GAINING TODAY|TOP GAINING STOCKS|BIGGEST GAINERS)\b', 'TOP GAINERS', msg)
    msg = re.sub(r'\b(?:WORST PERFORMERS|STOCKS LOSING TODAY|BIGGEST LOSERS|TOP LOSING STOCKS)\b', 'TOP LOSERS', msg)
    
    # Normalize market cap synonyms
    msg = re.sub(r'\b(?:LARGEST COMPANY|LARGEST COMPANIES|BIGGEST COMPANY|BIGGEST COMPANIES)\b', 'HIGHEST MARKET CAP', msg)
    msg = re.sub(r'\b(?:SMALLEST COMPANY|SMALLEST COMPANIES)\b', 'LOWEST MARKET CAP', msg)

    # Normalize valuation synonyms
    msg = re.sub(r'\b(?:CHEAPEST PE|LOW PE STOCKS|LOWEST PE COMPANIES)\b', 'LOWEST PE', msg)
    msg = re.sub(r'\b(?:EXPENSIVE STOCKS|HIGHEST PE COMPANIES)\b', 'HIGHEST PE', msg)

    # Normalize dividend synonyms
    msg = re.sub(r'\b(?:HIGHEST DIVIDEND COMPANIES|BEST DIVIDEND STOCKS|TOP DIVIDEND STOCKS|DIVIDEND STOCKS)\b', 'HIGHEST DIVIDEND YIELD', msg)
    msg = re.sub(r'\b(?:LOWEST DIVIDEND COMPANIES)\b', 'LOWEST DIVIDEND YIELD', msg)

    # Normalize sector strength synonyms
    msg = re.sub(r'\b(?:STRONGEST SECTOR TODAY|BEST PERFORMING SECTOR|LEADING SECTOR)\b', 'CANONICAL_STRONGEST_SECTOR', msg)
    msg = re.sub(r'\b(?:WEAKEST SECTOR TODAY|WORST PERFORMING SECTOR)\b', 'CANONICAL_WEAKEST_SECTOR', msg)

    return msg

def detect_intent(message, detected_stocks):
    """
    Analyzes user message and detected stock database entities to classify
    the exact market intelligence intent and extract structured parameters.
    """
    raw_upper = message.upper().strip()
    msg_upper = normalize_query(message)
    msg_lower = msg_upper.lower()
    params = {}

    # 1. Educational Finance Intent (Explicit Definitions & Explanations)
    edu_keywords = [
        "EXPLAIN PE RATIO", "WHAT IS PE RATIO", "EXPLAIN MARKET CAP", "WHAT IS MARKET CAP",
        "EXPLAIN DIVIDEND YIELD", "WHAT IS DIVIDEND YIELD", "EXPLAIN EPS", "WHAT IS EPS",
        "EXPLAIN BETA", "WHAT IS BETA", "EXPLAIN CAGR", "WHAT IS CAGR",
        "DIFFERENCE BETWEEN EQUITY", "WHAT IS AN EQUITY", "HOW DO DIVIDENDS WORK"
    ]
    if any(kw in raw_upper for kw in edu_keywords) or any(w in raw_upper for w in ["WHAT IS A ", "WHAT IS AN ", "EXPLAIN THE TERM "]):
        return {"intent": EDUCATIONAL_FINANCE, "params": {}}

    # 2. Recommendation Engine Intent (TASK 4 - "Suggest a good company", etc.)
    if "CANONICAL_RECOMMEND_STOCK" in msg_upper or any(kw in raw_upper for kw in [
        "WHICH STOCK SHOULD I BUY", "SUGGEST A GOOD COMPANY", "RECOMMEND A STOCK",
        "BEST STOCK TO INVEST", "GOOD STOCK TO BUY", "WHAT COMPANY TO BUY", "SUGGEST ME"
    ]):
        params["n"] = extract_top_n(message, default=5)
        return {"intent": RECOMMENDATION_ENGINE, "params": params}

    # 3. Market Cap Categories (Large Cap / Mid Cap / Small Cap)
    if "LARGE CAP" in msg_upper or "LARGECAP" in msg_upper:
        params["category"] = "large"
        params["n"] = extract_top_n(message, default=5)
        return {"intent": MARKET_CAP_CATEGORY, "params": params}
    if "MID CAP" in msg_upper or "MIDCAP" in msg_upper:
        params["category"] = "mid"
        params["n"] = extract_top_n(message, default=5)
        return {"intent": MARKET_CAP_CATEGORY, "params": params}
    if "SMALL CAP" in msg_upper or "SMALLCAP" in msg_upper:
        params["category"] = "small"
        params["n"] = extract_top_n(message, default=5)
        return {"intent": MARKET_CAP_CATEGORY, "params": params}

    # 4. Comparison Intent
    is_comparison_keyword = ("COMPARE" in msg_upper or " VS " in msg_upper or " VERSUS " in msg_upper or " OR " in msg_upper or "DIFFERENCE BETWEEN" in msg_upper)
    if is_comparison_keyword:
        symbols = [s.symbol for s in detected_stocks[:4]] if detected_stocks else []
        if len(symbols) < 2:
            # Try splitting by VS or AND to find ticker symbols
            parts = re.split(r'\s+(?:VS|VERSUS|AND|OR|,)\s+', raw_upper.replace("COMPARE", "").strip())
            for p in parts:
                clean_p = re.sub(r'[^A-Z0-9]', '', p.strip().split()[0]) if p.strip() else ""
                if len(clean_p) >= 2 and clean_p not in symbols and clean_p not in ["STOCKS", "COMPANIES"]:
                    symbols.append(f"{clean_p}.NS" if not clean_p.endswith((".NS", ".BO")) else clean_p)
        params["symbols"] = symbols[:4]
        if len(params["symbols"]) >= 2:
            return {"intent": STOCK_COMPARISON, "params": params}

    # 5. Market Summary & Breadth Intent
    summary_keywords = [
        "MARKET SUMMARY", "NIFTY SUMMARY", "SENSEX SUMMARY", "MARKET BREADTH",
        "MARKET OVERVIEW", "HOW IS THE MARKET", "MARKET STATUS", "ARE STOCKS UP"
    ]
    if any(kw in msg_upper for kw in summary_keywords):
        return {"intent": MARKET_SUMMARY, "params": {}}

    # 6. Sector Analysis Intent
    if "CANONICAL_STRONGEST_SECTOR" in msg_upper or "STRONGEST SECTOR" in raw_upper:
        return {"intent": SECTOR_ANALYSIS, "params": {"sector": None, "sort_by": "gainers", "n": 5}}
    if "CANONICAL_WEAKEST_SECTOR" in msg_upper or "WEAKEST SECTOR" in raw_upper:
        return {"intent": SECTOR_ANALYSIS, "params": {"sector": None, "sort_by": "losers", "n": 5}}

    sector_mentioned = detect_sector_in_message(message)
    is_sector_query = "SECTOR" in msg_upper or "INDUSTRY" in msg_upper or (
        sector_mentioned and any(w in msg_lower for w in ["best", "top", "good", "worst", "stocks", "company", "companies", "perform", "leader"])
    )
    if is_sector_query or (sector_mentioned and ("BEST " in raw_upper or "GOOD " in raw_upper or "TOP " in raw_upper)):
        params["sector"] = sector_mentioned
        params["n"] = extract_top_n(message, default=5)
        if "worst" in msg_lower or "loser" in msg_lower or "declin" in msg_lower or "drop" in msg_lower or "weakest" in msg_lower:
            params["sort_by"] = "losers"
        else:
            params["sort_by"] = "gainers"
        return {"intent": SECTOR_ANALYSIS, "params": params}

    # 7. Investment Analysis Intent (Growth, Value, Long Term, Short Term, Bluechip, Overvalued, Undervalued)
    inv_keywords = {
        "long_term": ["LONG TERM", "LONG-TERM", "RETIREMENT", "HOLD FOR YEARS"],
        "short_term": ["SHORT TERM", "SHORT-TERM", "MOMENTUM STOCKS", "SWING TRADE", "DAY TRADE"],
        "growth": ["GROWTH STOCKS", "HIGH GROWTH", "GROWTH COMPANIES", "FAST GROWING"],
        "value": ["VALUE STOCKS", "VALUE INVESTING", "GOOD VALUE", "CHEAP STOCKS"],
        "undervalued": ["UNDERVALUED", "UNDER VALUED", "DISCOUNTED", "BARGAIN STOCKS"],
        "overvalued": ["OVERVALUED", "OVER VALUED", "EXPENSIVE STOCKS"],
        "bluechip": ["BLUECHIP", "BLUE CHIP", "SAFE STOCKS", "STABLE STOCKS"]
    }
    for strategy, kws in inv_keywords.items():
        if any(kw in msg_upper for kw in kws):
            params["strategy"] = strategy
            params["n"] = extract_top_n(message, default=5)
            return {"intent": INVESTMENT_ANALYSIS, "params": params}

    # 8. Market Rankings Intent (Gainers, Losers, PE, Dividend, Market Cap)
    ranking_triggers = ["TOP ", "BEST ", "HIGHEST ", "LOWEST ", "WORST ", "LEADING ", "BIGGEST ", "GAINERS", "LOSERS", "RANK", "COMPANIES", "STOCKS"]
    if any(kw in msg_upper for kw in ranking_triggers) or "COMPANIES" in msg_upper:
        params["n"] = extract_top_n(message, default=5)
        if "TOP LOSERS" in msg_upper or "worst" in msg_lower or "loser" in msg_lower or "fall" in msg_lower or "drop" in msg_lower:
            params["metric"] = "losers"
        elif "TOP GAINERS" in msg_upper or "gainer" in msg_lower or "rise" in msg_lower or "jump" in msg_lower:
            params["metric"] = "gainers"
        elif "LOWEST PE" in msg_upper or ("pe" in msg_lower and ("lowest" in msg_lower or "low" in msg_lower or "cheap" in msg_lower)):
            params["metric"] = "pe_lowest"
        elif "HIGHEST PE" in msg_upper or ("pe" in msg_lower and ("highest" in msg_lower or "high" in msg_lower or "expensive" in msg_lower)):
            params["metric"] = "pe_highest"
        elif "LOWEST DIVIDEND" in msg_upper:
            params["metric"] = "dividend_lowest"
        elif "HIGHEST DIVIDEND" in msg_upper or "dividend" in msg_lower or "yield" in msg_lower or "payout" in msg_lower:
            params["metric"] = "dividend_highest"
        elif "LOWEST MARKET CAP" in msg_upper or "smallest" in msg_lower:
            params["metric"] = "low_market_cap"
        elif "HIGHEST MARKET CAP" in msg_upper or "largest" in msg_lower or "market cap" in msg_lower or "top " in msg_lower or "best " in msg_lower:
            params["metric"] = "market_cap"
        else:
            params["metric"] = "market_cap"
        return {"intent": MARKET_RANKINGS, "params": params}

    # 9. Single Stock Analysis Intent
    if len(detected_stocks) == 1 or "ANALYZE COMPANY" in msg_upper or "ANALYZE STOCK" in msg_upper:
        if detected_stocks:
            params["symbol"] = detected_stocks[0].symbol
            params["company_name"] = detected_stocks[0].company_name
        return {"intent": SINGLE_STOCK_ANALYSIS, "params": params}
    elif len(detected_stocks) > 1:
        params["symbols"] = [s.symbol for s in detected_stocks[:4]]
        return {"intent": STOCK_COMPARISON, "params": params}

    # 10. Fallback Logic (TASK 6): When no stock name exists and no explicit keyword matched
    # Determine general category rather than sending empty educational context
    if any(w in msg_lower for w in ["buy", "invest", "suggest", "recommend", "portfolio", "pick", "good"]):
        params["n"] = 5
        return {"intent": RECOMMENDATION_ENGINE, "params": params}
    if any(w in msg_lower for w in ["rank", "list", "top", "best", "companies", "stocks"]):
        params["n"] = extract_top_n(message, default=5)
        params["metric"] = "market_cap"
        return {"intent": MARKET_RANKINGS, "params": params}
    if any(w in msg_lower for w in ["sector", "industry"]):
        return {"intent": SECTOR_ANALYSIS, "params": {"sector": None, "sort_by": "gainers", "n": 5}}

    # Default to Educational Finance for general definitions / market questions
    return {"intent": EDUCATIONAL_FINANCE, "params": {}}
