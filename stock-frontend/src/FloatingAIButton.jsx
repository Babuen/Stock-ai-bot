import { useNavigate, useLocation } from "react-router-dom";
import { Bot } from "lucide-react";
import { motion } from "framer-motion";
import "./FloatingAIButton.css";

export default function FloatingAIButton() {
  const navigate = useNavigate();
  const location = useLocation();

  if (location.pathname === "/ai-chat") return null;

  return (
    <motion.button
      className="floating-ai-button"
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
      onClick={() => navigate("/ai-chat")}
      aria-label="Open AI Assistant"
    >
      <Bot className="floating-ai-button-icon" />
      <div className="floating-ai-tooltip">
        Ask MarketPulse AI
      </div>
    </motion.button>
  );
}