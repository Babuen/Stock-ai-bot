import { api } from "./api";

// Get all stocks
export const getStocks = async () => {
  try {
    const response = await api.get("/stocks/");
    return response.data;
  } catch (error) {
    console.error("Error fetching stocks:", error);
    throw error;
  }
};

// Normalize stock symbol
export const normalizeSymbol = (symbol) => {
  if (!symbol) return "";
  return symbol.trim().toUpperCase();
};

// Get details for a single stock
export const getStockDetails = async (symbol) => {
  try {
    const response = await api.get(`/stocks/${normalizeSymbol(symbol)}/`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching stock details for ${symbol}:`, error);
    throw error;
  }
};

// Get historical data for a stock
export const getStockHistory = async (symbol, period = "1mo") => {
  try {
    const response = await api.get(`/stocks/history/${normalizeSymbol(symbol)}/`, {
      params: { period },
    });
    return response.data;
  } catch (error) {
    console.error(`Error fetching stock history for ${symbol}:`, error);
    throw error;
  }
};

// Request an AI analysis for a stock
export const analyzeStock = async (symbol) => {
  try {
    const response = await api.post("/stocks/analyze/", {
      symbol: normalizeSymbol(symbol),
    });
    return response.data;
  } catch (error) {
    console.error(`Error analyzing stock ${symbol}:`, error);
    throw error;
  }
};

// Chat with AI
export const chatWithAI = async (message) => {
  try {
    const response = await api.post("/stocks/chat/", {
      message,
    });
    return response.data;
  } catch (error) {
    console.error("Error chatting with AI:", error);
    throw error;
  }
};

// Common error handler
export const getErrorMessage = (error) => {
  if (error.response?.data?.error) {
    return error.response.data.error;
  }

  if (error.response?.data?.detail) {
    return error.response.data.detail;
  }

  return error.message || "An unknown error occurred.";
};