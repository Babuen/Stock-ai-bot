import { useCallback, useState } from "react";

const KEY = "marketpulse-watchlist";

export default function useWatchlist() {
  const [symbols, setSymbols] = useState(() => {
    try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; }
  });
  const update = useCallback((next) => { setSymbols(next); localStorage.setItem(KEY, JSON.stringify(next)); }, []);
  const toggle = useCallback((symbol) => {
    const next = symbols.includes(symbol) ? symbols.filter((item) => item !== symbol) : [...symbols, symbol];
    update(next);
  }, [symbols, update]);
  return { symbols, toggle, contains: (symbol) => symbols.includes(symbol) };
}
