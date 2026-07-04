import { useEffect, useRef, useState } from "react";
import { chatWithAI } from "../services/stockService";

export default function StockAIChat() {
  const [isOpen, setIsOpen] = useState(false);
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "👋 Hi! I'm your Stock AI Assistant. Ask me about stocks, comparisons, or investment ideas.",
    },
  ]);

  const bottomRef = useRef(null);

  const suggestions = [
    "📈 Analyze TCS",
    "⚡ Compare TCS vs Infosys",
    "🏦 Best Banking Stocks",
    "🔥 Best Stocks Today",
  ];

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  const sendMessage = async (text = message) => {
    if (!text.trim()) return;

    const userMessage = {
      role: "user",
      content: text,
    };

    setMessages((prev) => [...prev, userMessage]);
    setMessage("");
    setLoading(true);

    try {
      const data = await chatWithAI(text);
      console.log("AI Response:", data);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer ?? data.response ?? "No response received.",
          comparison: data.comparison,
          stocks: data.stocks,
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "❌ Failed to connect to AI service.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Floating Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="fixed bottom-6 right-6 w-16 h-16 rounded-full bg-blue-600 text-white text-2xl shadow-lg hover:bg-blue-700 transition z-50"
      >
        🤖
      </button>

      {/* Chat Window */}
      {isOpen && (
        <div className="fixed bottom-24 right-6 w-96 h-[600px] bg-white rounded-xl shadow-2xl border flex flex-col z-50">

          {/* Header */}
          <div className="bg-blue-600 text-white p-4 font-bold rounded-t-xl flex justify-between items-center">
            <span>Stock AI Assistant</span>

            <button
              onClick={() => setIsOpen(false)}
              className="text-white"
            >
              ✕
            </button>
          </div>

          {/* Messages */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3">

            {messages.map((msg, index) => (
              <div
                key={index}
                className={`flex ${
                  msg.role === "user"
                    ? "justify-end"
                    : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[80%] rounded-xl px-4 py-3 whitespace-pre-wrap ${
                    msg.role === "user"
                      ? "bg-blue-600 text-white"
                      : "bg-gray-100 text-gray-800"
                  }`}
                >
                  {msg.content}

                  {msg.comparison &&
                    msg.stocks &&
                    msg.stocks.length >= 2 && (
                      <div className="mt-3 bg-white text-black border rounded-lg p-3">
                        <div className="grid grid-cols-2 gap-2 text-center">
                          <div className="font-semibold">
                            {msg.stocks[0]}
                          </div>

                          <div className="font-semibold">
                            {msg.stocks[1]}
                          </div>
                        </div>
                      </div>
                    )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex justify-start">
                <div className="bg-gray-100 rounded-xl px-4 py-3">
                  🤖 Analyzing stock data...
                </div>
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          {/* Suggestions */}
          <div className="px-3 py-2 border-t flex flex-wrap gap-2">
            {suggestions.map((item) => (
              <button
                key={item}
                onClick={() => sendMessage(item)}
                className="text-xs bg-gray-100 hover:bg-gray-200 px-3 py-1 rounded-full"
              >
                {item}
              </button>
            ))}
          </div>

          {/* Input */}
          <div className="p-3 border-t flex gap-2">
            <input
              type="text"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  sendMessage();
                }
              }}
              placeholder="Ask a stock question..."
              className="flex-1 border rounded-lg px-3 py-2 outline-none"
            />

            <button
              onClick={() => sendMessage()}
              disabled={loading}
              className="bg-blue-600 text-white px-4 rounded-lg hover:bg-blue-700 disabled:opacity-50"
            >
              Send
            </button>
          </div>
        </div>
      )}
    </>
  );
}