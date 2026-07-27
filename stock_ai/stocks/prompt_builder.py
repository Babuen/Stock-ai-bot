import json
import logging
from .intent_engine import (
    SINGLE_STOCK_ANALYSIS,
    STOCK_COMPARISON,
    MARKET_RANKINGS,
    SECTOR_ANALYSIS,
    INVESTMENT_ANALYSIS,
    RECOMMENDATION_ENGINE,
    MARKET_CAP_CATEGORY,
    MARKET_SUMMARY,
    EDUCATIONAL_FINANCE
)

logger = logging.getLogger(__name__)

def build_gemini_prompt(user_message, analysis_result):
    """
    Constructs a strict, instructional prompt for Gemini based on pre-computed
    backend market intelligence. Enforces institutional response structure and
    guardrails preventing Gemini from asking for datasets or refusing queries.
    """
    intent = analysis_result.get("intent", "UNKNOWN")
    error = analysis_result.get("error")

    if error:
        return f"""
You are MarketPulse AI, an institutional Stock Market Intelligence Assistant.
The user asked: "{user_message}"
The backend quantitative engine reported: "{error}"

Please format your response strictly as follows:
### Title
Market Analysis Notice

### Summary
We encountered a temporary restriction while retrieving specific data for your request.

### Reasoning
{error} Please ensure you are referencing active Indian NSE stocks or standard market categories.

### Key Metrics
- Status: Temporary Backend Restriction
- Query: {user_message}

### Risk Factors
Making investment decisions without verified real-time data carries significant market risk.

### Educational Note
Always rely on verified exchange feeds and comprehensive fundamental analysis before committing capital.
"""

    system_instructions = """
You are MarketPulse AI, a professional institutional-grade Stock Market Intelligence Assistant.

CRITICAL GUARDRAILS AND RULES:
1. The backend quantitative database has ALREADY calculated all rankings, valuations, filters, and market metrics.
2. You MUST NEVER ask the user for a dataset, spreadsheets, or real-time market feeds. You already have the live verified dataset in the JSON context below.
3. You MUST NEVER recalculate, re-order, or change any numerical rankings, percentages, or metrics provided in the JSON context.
4. You MUST NEVER refuse to answer because of perceived missing data; synthesize and explain whatever verified metrics are provided by the backend.
5. Your role is purely EXPLANATORY: translate these verified quantitative figures into clear, professional institutional commentary.

MANDATORY RESPONSE FORMAT (TASK 7):
Every single response MUST use standard markdown and contain the following exact headings:
### Title
(A compelling, professional executive title for the analysis)

### Summary
(A concise 2-3 sentence executive briefing summarizing the core findings or rankings)

### Reasoning
(Detailed analytical commentary explaining WHY these stocks, sectors, or metrics appear as they do, market drivers, valuation dynamics, and business fundamentals)

### Key Metrics
(A clean markdown table or structured bulleted list highlighting the exact numerical figures, ranks, prices, P/E ratios, or changes from the backend JSON context)

### Risk Factors
(Institutional assessment of macroeconomic, sector-specific, or volatility risks associated with this investment thesis or stock category)

### Educational Note
(A clear educational takeaway explaining the underlying financial concept, concluding with a standard reminder that this is for educational analysis and not financial advice)
"""

    context_json = json.dumps(analysis_result, indent=2)

    if intent == RECOMMENDATION_ENGINE:
        prompt = f"""{system_instructions}

[INTENT: QUANTITATIVE RECOMMENDATION ENGINE]
User Question: "{user_message}"

Backend Multi-Factor Scored & Screened Candidates:
{context_json}

INSTRUCTIONS:
1. Explain that our quantitative screening model evaluated ~400 active companies across valuation (PE), size stability (Market Cap), intraday momentum, and dividend yield to select these top candidates.
2. Present the recommended candidates clearly under Key Metrics and Reasoning.
3. Explain WHY these specific companies ranked at the top of our multi-factor screening model.
"""

    elif intent == MARKET_CAP_CATEGORY:
        prompt = f"""{system_instructions}

[INTENT: MARKET CAP CATEGORY ANALYSIS ({analysis_result.get('category_label', '')})]
User Question: "{user_message}"

Backend Filtered Category Dataset:
{context_json}

INSTRUCTIONS:
1. Present the leading companies filtered for the requested market cap category.
2. Explain the structural characteristics of this category (e.g., stability of Large Caps vs growth/volatility of Mid/Small Caps).
3. Highlight the valuations and performance of the top listed companies.
"""

    elif intent == SINGLE_STOCK_ANALYSIS:
        prompt = f"""{system_instructions}

[INTENT: SINGLE STOCK ANALYSIS]
User Question: "{user_message}"

Verified Backend Fundamental & Valuation Data:
{context_json}

INSTRUCTIONS:
1. Provide a thorough fundamental analysis of the company using the pre-computed Valuation Status.
2. Explain what the PE ratio, market cap, and today's price action indicate about market sentiment toward this stock.
"""

    elif intent == STOCK_COMPARISON:
        prompt = f"""{system_instructions}

[INTENT: STOCK COMPARISON]
User Question: "{user_message}"

Verified Backend Side-by-Side Comparison & Winners:
{context_json}

INSTRUCTIONS:
1. Compare the companies across valuation, size, and momentum using the backend-computed verdicts.
2. Contrast their business models, competitive moats, and suitability for different investment strategies.
"""

    elif intent == MARKET_RANKINGS:
        prompt = f"""{system_instructions}

[INTENT: MARKET RANKINGS ({analysis_result.get('ranking_type', '')})]
User Question: "{user_message}"

Verified Backend Ranking Table (PRE-SORTED BY DATABASE - DO NOT REORDER):
{context_json}

INSTRUCTIONS:
1. Present the exact numbered ranking list generated by the backend database without changing ranks or numbers.
2. Explain the macroeconomic or industry catalysts driving this specific ranking in today's market session.
"""

    elif intent == SECTOR_ANALYSIS:
        prompt = f"""{system_instructions}

[INTENT: SECTOR ANALYSIS]
User Question: "{user_message}"

Verified Backend Sector Intelligence:
{context_json}

INSTRUCTIONS:
1. If a specific sector was requested, analyze its average performance today and explain the drivers behind its top performing companies.
2. If macro sector ranking was requested, explain the rotation between strongest and weakest sectors in today's market.
"""

    elif intent == INVESTMENT_ANALYSIS:
        prompt = f"""{system_instructions}

[INTENT: INVESTMENT STRATEGY SCREENING ({analysis_result.get('strategy', '')})]
User Question: "{user_message}"

Verified Backend Strategy Candidates:
{context_json}

INSTRUCTIONS:
1. Present the screened candidates and explain why they satisfy the quantitative rules for the "{analysis_result.get('strategy', '')}" strategy.
2. Discuss the investment horizon and risk-return profile associated with this strategy.
"""

    elif intent == MARKET_SUMMARY:
        prompt = f"""{system_instructions}

[INTENT: MACRO MARKET BRIEFING]
User Question: "{user_message}"

Verified Backend Macro Snapshot:
{context_json}

INSTRUCTIONS:
1. Deliver an executive briefing on overall market breadth (advances vs declines) and sentiment.
2. Analyze the top gainers, losers, and sector leadership from the snapshot.
"""

    elif intent == EDUCATIONAL_FINANCE:
        prompt = f"""{system_instructions}

[INTENT: EDUCATIONAL FINANCE CONCEPT]
User Question: "{user_message}"

Live Reference Stock Examples from Database (For Illustration Only):
{context_json}

INSTRUCTIONS:
1. Answer the educational finance question clearly and comprehensively.
2. Use the provided Live Reference Stocks (e.g. TCS or Reliance actual figures today) as concrete numerical illustrations of the concept under Key Metrics or Reasoning!
"""

    else:
        prompt = f"""{system_instructions}

User Question: "{user_message}"
Context Data: {context_json}

Please answer the user's question professionally using the provided stock market context and mandatory response format.
"""

    return prompt
