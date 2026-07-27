import { BrowserRouter, NavLink, Route, Routes, useLocation } from "react-router-dom";
import DashboardPage from "./pages/DashboardPage";
import HeatmapPage from "./pages/HeatmapPage";
import PortfolioPage from "./pages/PortfolioPage";
import StockDetailsPage from "./pages/StockDetailsPage";
import AIChatPage from "./pages/AIChatPage"; // <-- Import the new page
import FloatingAIButton from "./FloatingAIButton";
import "./App.css";

function AppContent() {
  const location = useLocation();
  const showHeader = location.pathname !== '/ai-chat';
  const isAIChat = location.pathname === '/ai-chat';
  const isHeatmap = location.pathname === '/heatmap';

  return (
    <>
      {showHeader && (
        <header className="app-header">
          <NavLink className="brand" to="/"><span>↗</span> MarketPulse</NavLink>
          <nav>
            <NavLink to="/" end>Dashboard</NavLink>
            <NavLink to="/heatmap">Heatmap</NavLink>
            <NavLink to="/portfolio">Portfolio</NavLink>
          </nav>
        </header>
      )}
      <main className={isAIChat ? "main-ai-chat" : isHeatmap ? "main-full-width" : "app-shell"}>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/heatmap" element={<HeatmapPage />} />
          <Route path="/portfolio" element={<PortfolioPage />} />
          <Route path="/stocks/:symbol" element={<StockDetailsPage />} />
          <Route path="/ai-chat" element={<AIChatPage />} />
          <Route path="*" element={<DashboardPage />} /> {/* Redirect to dashboard */}
        </Routes>
      </main>
      <FloatingAIButton />
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AppContent />
    </BrowserRouter>
    
  );
}
