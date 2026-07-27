import json
import os
import time
import logging

from google import genai

from django.core.cache import cache
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Stock
from .services import (
    StockDataError,
    analyze_stock,
    get_active_stocks,
    get_multiple_stocks,
    get_stock_data,
    get_stock_history,
)
from .intent_engine import detect_intent, STOCK_COMPARISON, SINGLE_STOCK_ANALYSIS
from .market_intelligence import execute_backend_analysis
from .prompt_builder import build_gemini_prompt

logger = logging.getLogger(__name__)


def find_stocks_in_message(message):
    message = message.upper()

    matched_stocks = []

    stocks = Stock.objects.filter(is_active=True)

    for stock in stocks:
        # Match on the symbol (e.g., "TCS")
        symbol_without_suffix = stock.symbol.replace(".NS", "")
        if f" {symbol_without_suffix} " in f" {message} " or message.endswith(f" {symbol_without_suffix}") or message.startswith(f"{symbol_without_suffix} "):
            matched_stocks.append(stock)
            continue
        
        # Match on the full company name
        company_name = stock.company_name.upper()
        if company_name in message:
            matched_stocks.append(stock)
            continue

        # Match on significant words in the company name
        company_words = company_name.replace("LTD", "").replace("LIMITED", "").replace("&", " ").split()
        for word in company_words:
            # Avoid common words, require some length, and check for whole word match
            if len(word) > 3 and word not in ["BANK", "INDIA"] and f" {word} " in f" {message} ":
                matched_stocks.append(stock)
                break

    return matched_stocks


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
    logger.error("Gemini chat failed after all retries.", exc_info=True)
    return None # Return None if all retries fail

class StockChatView(APIView):
    def post(self, request):
        message = request.data.get("message", "").strip()

        if not message:
            return Response(
                {"error": "Message is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                raise StockDataError("GEMINI_API_KEY is not configured on the server.")
            client = genai.Client(api_key=api_key)

            # 1. Detect stock entities in user message
            detected_stocks = find_stocks_in_message(message)
            logger.info("Detected stocks for message '%s': %s", message, [s.symbol for s in detected_stocks])

            # 2. Intent Detection
            intent_data = detect_intent(message, detected_stocks)
            intent = intent_data["intent"]
            params = intent_data["params"]
            logger.info("Detected Intent: %s, Params: %s", intent, params)

            # 3. Backend Analysis
            analysis_result = execute_backend_analysis(intent, params, detected_stocks)

            # 4. Prompt Builder
            prompt = build_gemini_prompt(message, analysis_result)

            # 5. Gemini Explanation
            response = _generate_gemini_content_with_retry(client, prompt)
            answer = response.text if response else \
                "⚠️ AI service is currently busy. Please try again in a minute."

            # 6. Formatted Response
            stocks_list = []
            is_comparison = (intent == STOCK_COMPARISON)
            if intent == STOCK_COMPARISON:
                stocks_list = [s.get("symbol") for s in analysis_result.get("stocks", []) if s.get("symbol")]
            elif intent == SINGLE_STOCK_ANALYSIS and analysis_result.get("stock"):
                stocks_list = [analysis_result["stock"].get("symbol")]
            elif detected_stocks:
                stocks_list = [s.symbol for s in detected_stocks]

            return Response(
                {
                    "answer": answer,
                    "intent": intent,
                    "comparison": is_comparison,
                    "stocks": stocks_list,
                    "backend_analysis": analysis_result
                }
            )
        
        except StockDataError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        
        except Exception as exc:
            logger.exception("An unexpected error occurred in StockChatView: %s", exc)
            return Response(
                {"error": str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

class StockPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class StockView(APIView):
    def get(self, request, symbol):
        try:
            return Response(get_stock_data(symbol))
        except StockDataError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_404_NOT_FOUND,
            )


class StockListView(APIView):
    """
    Return an array for legacy clients;
    paginate when page parameters are supplied.
    """

    def get(self, request):
        is_paginated = (
            "page" in request.query_params
            or "page_size" in request.query_params
        )

        # ------------------------------------------------------------------
        # Full-response caching for standard dashboard load (no pagination):
        # ------------------------------------------------------------------
        if not is_paginated:
            cache_key = "dashboard:list"
            cached_data = cache.get(cache_key)
            if cached_data is not None:
                logger.debug("StockListView cache hit for %s.", cache_key)
                return Response(cached_data)

        queryset = get_active_stocks()

        if is_paginated:
            paginator = StockPagination()

            page = paginator.paginate_queryset(
                queryset,
                request,
                view=self,
            )

            return paginator.get_paginated_response(
                get_multiple_stocks(page)
            )

        data = get_multiple_stocks(queryset)
        cache.set("dashboard:list", data, 60)
        return Response(data)


class StockHistoryView(APIView):
    def get(self, request, symbol):
        try:
            data = get_stock_history(
                symbol,
                request.query_params.get("period", "1mo"),
            )

            return Response(data)

        except StockDataError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class AnalyzeStockView(APIView):
    def post(self, request):
        symbol = str(
            request.data.get("symbol", "")
        ).strip()

        if not symbol:
            return Response(
                {"detail": "symbol is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            return Response(analyze_stock(symbol))

        except StockDataError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
           
