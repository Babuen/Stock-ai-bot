import json
import os
import re
import time
import logging
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

import yfinance as yf
from django.conf import settings
from django.core.cache import cache

from .models import Stock


ALLOWED_PERIODS = {"1mo", "3mo", "6mo", "1y"}

# ---------------------------------------------------------------------------
# Cache TTL constants — read from settings so they can be tuned per-env
# without touching application code.
# ---------------------------------------------------------------------------
# Live price / change_percent: 5 minutes
STOCK_CACHE_TIMEOUT   = getattr(settings, "STOCK_CACHE_TIMEOUT",      300)
# Daily price history (charts): 1 hour — bars only change once per session
HISTORY_CACHE_TIMEOUT = getattr(settings, "HISTORY_CACHE_TIMEOUT",  3_600)
# Gemini AI analysis: 1 hour — expensive to generate, slow-changing data
ANALYSIS_CACHE_TIMEOUT = getattr(settings, "ANALYSIS_CACHE_TIMEOUT", 3_600)
# Active stock list from DB: 5 minutes — admin-managed, rarely changes
STOCK_LIST_CACHE_TIMEOUT = getattr(settings, "STOCK_LIST_CACHE_TIMEOUT", 300)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Cache-stampede prevention
# ---------------------------------------------------------------------------
# When many threads request the same symbol simultaneously and all see a
# cache miss, they would all call Yahoo Finance at once.  _symbol_locks is a
# dict of per-symbol threading.Lock objects.  The first thread to acquire a
# lock fetches from Yahoo and populates the cache; subsequent threads block
# until the lock is released, then find the value already in cache.
#
# _locks_mutex guards the _symbol_locks dict itself so that concurrent
# threads cannot race while creating new Lock objects.
# ---------------------------------------------------------------------------
_symbol_locks: dict = {}
_locks_mutex = threading.Lock()

class StockDataError(Exception):
    """Raised when a stock or its market data cannot be fetched."""


def normalize_symbol(symbol):
    symbol = str(symbol).strip().upper()
    if not symbol:
        raise StockDataError("A stock symbol is required.")
    return symbol if "." in symbol else f"{symbol}.NS"


def get_active_stocks():
    """
    Return a list of plain dicts for every active Stock record.

    Each dict contains exactly the fields the application consumes:
        {'symbol': 'TCS.NS', 'company_name': 'Tata Consultancy Services', 'sector': 'Technology'}

    WHY DICTS INSTEAD OF MODEL INSTANCES?

    The original implementation cached a list of Django model instances
    (list[Stock]).  Model instances carry significant hidden overhead:

      1. SIZE: A pickled Stock instance is 2-5 KB.  A plain dict with the
         same three string fields is 150-300 bytes.  For 20 stocks that
         is 40-100 KB vs 3-6 KB — a 10-25x reduction in cache memory.

      2. REDIS SAFETY: Pickling model instances embeds the fully-qualified
         class path and field layout.  If the Stock model gains or loses
         a field (migration), cached bytes in Redis/FileBasedCache become
         undeserializable and cause crashes until the cache is flushed.
         Plain dicts never embed ORM metadata, so they are migration-safe.

      3. CORRECTNESS: Every caller only reads .symbol from the list.
         get_multiple_stocks() → record["symbol"]
         StockListView         → passes slice to get_multiple_stocks()
         Caching the ORM machinery alongside those three strings is waste.

    The cached value is a Python list of dicts, not a QuerySet.  Callers
    that previously used `record.symbol` now use `record["symbol"]`.
    """
    cache_key = "stocks:active_list"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    # .values() returns a QuerySet of plain dicts — no ORM state included.
    # list() evaluates it immediately so the cache stores a stable snapshot.
    records = list(
        Stock.objects
        .filter(is_active=True)
        .order_by("symbol")
        .values("symbol", "company_name", "sector")
    )
    cache.set(cache_key, records, STOCK_LIST_CACHE_TIMEOUT)
    return records


class ActiveStockRecord:
    """
    Lightweight in-memory wrapper representing an active stock record.
    Provides attribute access (.symbol, .company_name, .sector) to preserve
    compatibility with callers that previously received a Django ORM model instance,
    while avoiding database queries on every lookup.
    """
    __slots__ = ("symbol", "company_name", "sector")

    def __init__(self, symbol, company_name, sector=""):
        self.symbol = symbol
        self.company_name = company_name
        self.sector = sector

    def __repr__(self):
        return f"<ActiveStockRecord: {self.symbol} — {self.company_name}>"


def get_active_stock(symbol):
    symbol = normalize_symbol(symbol)
    
    # ------------------------------------------------------------------
    # Zero-DB lookup optimization:
    # Instead of executing Stock.objects.filter(is_active=True).get(symbol=symbol)
    # on every call (which caused 400 redundant PostgreSQL queries per dashboard load),
    # we first check the already cached active stock list in LocMemCache.
    # ------------------------------------------------------------------
    try:
        active_list = get_active_stocks()
        for record in active_list:
            if record["symbol"] == symbol:
                return ActiveStockRecord(
                    symbol=record["symbol"],
                    company_name=record["company_name"],
                    sector=record.get("sector", "")
                )
    except Exception as exc:
        logger.warning("Error reading from active stocks cache: %s. Falling back to DB.", exc)

    # Fallback to database query if the symbol was not found in the cached list
    # (e.g., if a new stock was just activated and cache hasn't expired yet).
    try:
        record = Stock.objects.filter(is_active=True).values("symbol", "company_name", "sector").get(symbol=symbol)
        return ActiveStockRecord(
            symbol=record["symbol"],
            company_name=record["company_name"],
            sector=record.get("sector", "")
        )
    except Stock.DoesNotExist as exc:
        raise StockDataError(f"{symbol} is not in the active stock universe.") from exc



def get_stock_data(symbol):
    """
    Fetch live market data for a single stock from Yahoo Finance.

    Request strategy — lazy conditional fallback (Option C):

        1. Always call ticker.info first.  During market hours, ticker.info
           reliably contains currentPrice and previousClose, so this is the
           only request made (1 request per stock).

        2. Only if ticker.info is missing price data — which happens on
           weekends, public holidays, and after market hours — call
           ticker.history(period="5d") as a fallback.  This preserves
           the correct price from the most recent trading session.

    Why not remove ticker.history() entirely (Option B)?
        ticker.info["currentPrice"] returns None whenever markets are closed.
        Without the fallback, every stock shows price=None → formatCurrency()
        renders ₹0.00 on the dashboard every weekend, every holiday, and every
        evening after 15:30 IST.  That is a UI regression, not a safe removal.

    Why not always call both (Option A)?
        ticker.history() is unnecessary overhead on market days.  During the
        hours users are most actively using this app, every stock has a live
        currentPrice in ticker.info.  Calling history() unconditionally wastes
        one full HTTP round-trip per stock.

    Net result:
        Market hours  (Mon–Fri 09:15–15:30 IST): 1 request  — 50% reduction
        Off-hours / weekends / holidays          : 2 requests — same as before,
                                                   with full data reliability
    """
    stock_record = get_active_stock(symbol)
    cache_key = f"stocks:detail:{stock_record.symbol}"

    # Fast path — cache hit.  No lock needed; reading a cached value is cheap.
    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    # ------------------------------------------------------------------
    # Stampede prevention
    # ------------------------------------------------------------------
    # Multiple threads (from ThreadPoolExecutor) or multiple concurrent
    # HTTP requests can all see a cache miss at the same instant and race
    # to call Yahoo Finance for the same symbol.  A per-symbol Lock ensures
    # only one thread performs the expensive fetch; all others block and
    # then find the result in cache when they re-check after the lock.
    #
    # _locks_mutex protects the _symbol_locks dict itself so that two
    # threads cannot simultaneously create a new Lock for the same symbol.
    # ------------------------------------------------------------------
    with _locks_mutex:
        if stock_record.symbol not in _symbol_locks:
            _symbol_locks[stock_record.symbol] = threading.Lock()
        sym_lock = _symbol_locks[stock_record.symbol]

    with sym_lock:
        # Re-check cache inside the lock.  The thread that just released
        # the lock will have populated the cache; subsequent waiters must
        # not call Yahoo again.
        cached = cache.get(cache_key)
        if cached is not None:
            return cached

        # ------------------------------------------------------------------
        # Request 1 (always): ticker.info
        # Provides: currentPrice, previousClose, marketCap, trailingPE.
        # Also exposes alternative keys Yahoo uses inconsistently:
        #   "regularMarketPrice"          -> same as currentPrice
        #   "regularMarketPreviousClose"  -> same as previousClose
        # Trying both key names reduces reliance on the history() fallback.
        # ------------------------------------------------------------------
        try:
            ticker = yf.Ticker(stock_record.symbol)
            info = ticker.info
        except Exception as exc:
            raise StockDataError("Yahoo Finance is temporarily unavailable.") from exc

        # info is an empty dict (not None) when Yahoo returns no data.
        if not info:
            raise StockDataError(f"No market data found for {stock_record.symbol}.")

        # Try the primary key first; fall back to Yahoo's alternative key name.
        current_price  = info.get("currentPrice")  or info.get("regularMarketPrice")
        previous_close = info.get("previousClose") or info.get("regularMarketPreviousClose")

        # ------------------------------------------------------------------
        # Request 2 (conditional): ticker.history — ONLY when info is missing
        # price data.  This happens on weekends, public holidays, after-hours,
        # and for newly listed or suspended securities.
        # During normal market hours this block is never entered.
        # ------------------------------------------------------------------
        if current_price is None or previous_close is None:
            logger.debug(
                "%s: ticker.info missing price data "
                "(currentPrice=%s, previousClose=%s) — fetching history as fallback.",
                stock_record.symbol,
                current_price,
                previous_close,
            )
            try:
                history = yf.Ticker(stock_record.symbol).history(period="5d")
                if not history.empty:
                    if current_price is None:
                        current_price = float(history["Close"].iloc[-1])
                    if previous_close is None and len(history) > 1:
                        previous_close = float(history["Close"].iloc[-2])
            except Exception as hist_exc:
                logger.warning(
                    "%s: history fallback also failed: %s",
                    stock_record.symbol,
                    hist_exc,
                )

        # ------------------------------------------------------------------
        # Compute change_percent.
        # Defaults to 0 if both values are still None after the fallback.
        # ------------------------------------------------------------------
        change_percent = 0
        if current_price is not None and previous_close:
            change_percent = round(
                ((float(current_price) - float(previous_close)) / float(previous_close)) * 100,
                2,
            )

        # ------------------------------------------------------------------
        # Build response dict and populate cache.
        # symbol / name / sector come from PostgreSQL — never from Yahoo.
        # Ensure numeric fields (pe_ratio, market_cap) are valid floats/ints
        # or None, preventing scraped strings ("N/A", "Infinity", "NaN") from
        # leaking into JSON responses and crashing frontend components.
        # ------------------------------------------------------------------
        raw_pe = info.get("trailingPE")
        pe_ratio = None
        if raw_pe is not None:
            try:
                val = float(raw_pe)
                if val == val and val != float("inf") and val != float("-inf"):
                    pe_ratio = round(val, 2)
            except (ValueError, TypeError):
                pe_ratio = None

        raw_mc = info.get("marketCap")
        market_cap = None
        if raw_mc is not None:
            try:
                val = float(raw_mc)
                if val == val and val != float("inf") and val != float("-inf"):
                    market_cap = int(val)
            except (ValueError, TypeError):
                market_cap = None

        raw_dy = info.get("dividendYield") or info.get("trailingAnnualDividendYield")
        dividend_yield = None
        if raw_dy is not None:
            try:
                val = float(raw_dy)
                if val == val and val != float("inf") and val != float("-inf"):
                    # Yahoo sometimes returns as decimal (e.g. 0.015) or percentage (1.5)
                    dividend_yield = round(val * 100 if val < 1 else val, 2)
            except (ValueError, TypeError):
                dividend_yield = None

        raw_high = info.get("fiftyTwoWeekHigh")
        high_52 = None
        if raw_high is not None:
            try:
                val = float(raw_high)
                if val == val and val != float("inf") and val != float("-inf"):
                    high_52 = round(val, 2)
            except (ValueError, TypeError):
                high_52 = None

        raw_low = info.get("fiftyTwoWeekLow")
        low_52 = None
        if raw_low is not None:
            try:
                val = float(raw_low)
                if val == val and val != float("inf") and val != float("-inf"):
                    low_52 = round(val, 2)
            except (ValueError, TypeError):
                low_52 = None

        raw_eps = info.get("trailingEps") or info.get("epsTrailingTwelveMonths")
        eps = None
        if raw_eps is not None:
            try:
                val = float(raw_eps)
                if val == val and val != float("inf") and val != float("-inf"):
                    eps = round(val, 2)
            except (ValueError, TypeError):
                eps = None

        data = {
            "symbol":         stock_record.symbol,
            "name":           stock_record.company_name,
            "sector":         stock_record.sector,
            "price":          round(float(current_price), 2) if current_price is not None else None,
            "market_cap":     market_cap,
            "pe_ratio":       pe_ratio,
            "change_percent": change_percent,
            "dividend_yield": dividend_yield,
            "high_52":        high_52,
            "low_52":         low_52,
            "eps":            eps,
        }
        cache.set(cache_key, data, STOCK_CACHE_TIMEOUT)
        return data


# Maximum number of threads used when fetching stock data concurrently.
# Capped at 20 to avoid overwhelming Yahoo Finance with too many simultaneous
# connections, which can trigger rate-limiting or temporary IP bans.
# Raising this number does not improve performance beyond Yahoo's own
# per-IP connection limits.
_FETCH_MAX_WORKERS = 20


def _fetch_stock_safe(symbol):
    """
    Worker function executed inside a thread-pool thread.

    Calls get_stock_data() for a single symbol and returns the result dict,
    or None if the data could not be retrieved.  Returning None instead of
    re-raising keeps the rest of the concurrent batch alive — a single
    failing ticker must never abort the whole dashboard response.

    Thread-safety notes:
    - Django's ORM uses thread-local database connections, so concurrent
      DB reads from multiple threads are safe out of the box.
    - django.core.cache (LocMemCache) uses an internal threading.Lock and
      is safe for concurrent reads and writes.
    - yf.Ticker() is instantiated fresh inside get_stock_data(), so no
      shared mutable state exists between threads.
    """
    try:
        return get_stock_data(symbol)
    except StockDataError as exc:
        # Log at WARNING so operators can see which tickers are unavailable
        # without raising an exception that would abort the entire response.
        logger.warning("Skipping %s in concurrent fetch: %s", symbol, exc)
        return None
    except Exception as exc:
        # Catch any unexpected error (e.g. network timeout, yfinance bug)
        # so that one broken ticker cannot crash the whole dashboard.
        logger.exception("Unexpected error fetching %s: %s", symbol, exc)
        return None


def get_multiple_stocks(stock_records=None):
    """
    Return a list of stock-data dicts for every active stock record.

    BEFORE (sequential):
        Each get_stock_data() call blocks until Yahoo Finance responds.
        Total wall-clock time  =  N  x  avg_yahoo_latency
        Example: 20 stocks x 1 s each  =  ~20 s

    AFTER (concurrent with ThreadPoolExecutor):
        All N requests are dispatched simultaneously.  The main thread
        blocks only until the *slowest* single response arrives.
        Total wall-clock time  ≈  max(individual_yahoo_latency)
        Example: 20 stocks, slowest takes 2 s  =  ~2 s  (10x improvement)

    The returned list preserves the same ordering as the input queryset
    because executor.map() yields results in submission order.
    Stocks that fail to load are silently excluded from the list,
    which is the same behaviour as the previous implementation.
    """
    records = list(stock_records if stock_records is not None else get_active_stocks())

    if not records:
        # Nothing to fetch — return early to avoid spawning a thread pool.
        return []

    # Determine the number of workers: never more than the number of stocks
    # we actually need to fetch, and never more than the configured ceiling.
    # This prevents creating 20 idle threads when only 3 stocks are requested.
    num_workers = min(_FETCH_MAX_WORKERS, len(records))

    symbols = [record["symbol"] for record in records]

    # ThreadPoolExecutor is used (not ProcessPoolExecutor) because:
    #   1. The work is I/O-bound (network requests to Yahoo Finance).
    #   2. Python threads release the GIL during I/O, so true concurrency
    #      is achieved even under CPython.
    #   3. Threads share the same process memory — no serialization cost.
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        # executor.map() dispatches all symbols concurrently and returns
        # results *in the same order as the input list*.  This guarantees
        # the API response order is stable across requests.
        results = executor.map(_fetch_stock_safe, symbols)

    # Filter out None values (stocks that failed to load).
    # This mirrors the original `except StockDataError: continue` behaviour.
    stocks = [data for data in results if data is not None]

    logger.debug(
        "get_multiple_stocks: fetched %d/%d stocks concurrently with %d workers.",
        len(stocks),
        len(records),
        num_workers,
    )

    return stocks


def get_stock_history(symbol, period="1mo"):
    stock_record = get_active_stock(symbol)
    if period not in ALLOWED_PERIODS:
        raise StockDataError(
            f"Invalid period. Choose one of: {', '.join(sorted(ALLOWED_PERIODS))}."
        )
    cache_key = f"stocks:history:{stock_record.symbol}:{period}"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached
    try:
        history = yf.Ticker(stock_record.symbol).history(period=period, interval="1d")
    except Exception as exc:
        raise StockDataError("Yahoo Finance is temporarily unavailable.") from exc
    if history.empty:
        raise StockDataError(f"No historical data found for {stock_record.symbol}.")
    data = [
        {"date": index.strftime("%Y-%m-%d"), "close": round(float(row["Close"]), 2)}
        for index, row in history.iterrows()
    ]
    # History data changes once per trading day — use the longer TTL.
    cache.set(cache_key, data, HISTORY_CACHE_TIMEOUT)
    return data


def _generate_gemini_content_with_retry(client, prompt):
    """Calls Gemini API with retry logic for server errors."""
    retries = 3
    delay = 2  # seconds
    for attempt in range(retries):
        try:
            # Suggest using a newer, more stable model if possible.
            model_name = os.environ.get("GEMINI_MODEL", "gemini-1.5-flash")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )
            return response
        except Exception as exc:
            # Use "ServerError" from the exception string to avoid direct import dependency
            if "ServerError" in str(type(exc)) and attempt < retries - 1:
                logger.warning(
                    "Gemini server error, attempt %d/%d. Retrying in %d seconds...",
                    attempt + 1, retries, delay
                )
                time.sleep(delay)
    
    logger.error("Gemini analysis failed after all retries.", exc_info=True)
    return None # Return None if all retries fail


def analyze_stock(symbol):
    stock_record = get_active_stock(symbol)
    cache_key = f"stocks:analysis:{stock_record.symbol}"

    cached = cache.get(cache_key)
    if cached is not None:
        return cached

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise StockDataError("GEMINI_API_KEY is not configured on the server.")

    try:
        from google import genai
    except ImportError as exc:
        raise StockDataError(
            "The google-genai package is not installed."
        ) from exc

    stock = get_stock_data(stock_record.symbol)
    history = get_stock_history(stock_record.symbol, "3mo")

    first_close = history[0]["close"]
    trend_percent = (
        round(((history[-1]["close"] - first_close) / first_close) * 100, 2)
        if first_close
        else 0
    )

    prompt = f"""Analyze this stock using only the supplied data.
This is educational information, not personalized financial advice.

Fundamentals: {json.dumps(stock)}
Three-month historical trend: {trend_percent:+.2f}%

Return valid JSON only with exactly these keys:
{{"strengths":["concise point"],
"risks":["concise point"],
"investment_outlook":"balanced concise outlook",
"sentiment":"Bullish, Bearish, or Neutral"}}

Explicitly acknowledge where the supplied data is insufficient.
"""

    try:
        client = genai.Client(api_key=api_key)
        response = _generate_gemini_content_with_retry(client, prompt)

        if response and response.text:
            raw = response.text
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if not match:
                raise StockDataError("No valid JSON found in Gemini response.")
            data = json.loads(match.group(0))
            # AI analysis is expensive to regenerate — use the longer TTL.
            cache.set(cache_key, data, ANALYSIS_CACHE_TIMEOUT)
            return data

        # Fallback if Gemini fails after all retries
        fallback_message = "⚠️ AI service is currently busy. Please try again in a minute."
        return {
            "strengths": [fallback_message],
            "risks": ["AI-generated analysis is temporarily unavailable."],
            "investment_outlook": "Could not generate an investment outlook due to a temporary service issue.",
            "sentiment": "Neutral",
            "is_fallback": True,
        }

    except (json.JSONDecodeError, AttributeError, StockDataError) as exc:
        raise StockDataError(f"Could not process Gemini response: {exc}") from exc
    except Exception as exc:
        raise StockDataError(
            f"Gemini error: {str(exc)}"
        ) from exc