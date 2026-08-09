import { BrowserRouter, NavLink, Route, Routes, useLocation } from "react-router-dom";
import { BookOpen } from "lucide-react";
import DashboardPage from "./pages/DashboardPage";
import HeatmapPage from "./pages/HeatmapPage";
import PortfolioPage from "./pages/PortfolioPage";
import StockDetailsPage from "./pages/StockDetailsPage";
import AIChatPage from "./pages/AIChatPage"; // <-- Import the new page
import LearningPage from "./pages/LearningPage";
import FloatingAIButton from "./FloatingAIButton";
import "./App.css";

function AppContent() {
  const location = useLocation();
  const showHeader = location.pathname !== '/ai-chat';
  const isAIChat   = location.pathname === '/ai-chat';
  const isHeatmap  = location.pathname === '/heatmap';
  const isLearning = location.pathname === '/learn';

  return (
    <>
      {showHeader && (
        <header className="app-header">
          <NavLink className="brand" to="/"><span>↗</span> MarketPulse</NavLink>
          <nav>
            <NavLink to="/" end>Dashboard</NavLink>
            <NavLink to="/heatmap">Heatmap</NavLink>
            <NavLink to="/portfolio">Portfolio</NavLink>
            <NavLink to="/learn" className={({ isActive }) => isActive ? 'active learn-nav-link' : 'learn-nav-link'}>
              <BookOpen size={14} style={{ marginRight: 5, verticalAlign: 'middle' }} />
              Learning
            </NavLink>
          </nav>
        </header>
      )}
      <main className={isAIChat ? "main-ai-chat" : (isHeatmap || isLearning) ? "main-full-width" : "app-shell"}>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/heatmap" element={<HeatmapPage />} />
          <Route path="/portfolio" element={<PortfolioPage />} />
          <Route path="/stocks/:symbol" element={<StockDetailsPage />} />
          <Route path="/ai-chat" element={<AIChatPage />} />
          <Route path="/learn" element={<LearningPage />} />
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
