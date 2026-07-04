import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { chatWithAI, getErrorMessage } from "../services/stockService";

import ChatHeader from "../ChatHeader.jsx";
import ChatMessages from "../ChatMessages.jsx";

import ChatInput from "./ChatInput";
import SuggestedQuestions from "./SuggestedQuestions";

import "../ai-chat.css";
const AIChatPage = () => {
  const [messages, setMessages] = useState([
    {
      sender: 'ai',
      text: "Hello! I'm your AI stock market assistant. How can I help you today?",
    },
  ]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSendMessage = async (messageText) => {
    if (!messageText.trim()) return;

    const newUserMessage = { sender: 'user', text: messageText };
    setMessages((prev) => [...prev, newUserMessage]);
    setIsLoading(true);

    try {
      const response = await chatWithAI(messageText);
      const aiMessage = {
        sender: 'ai',
        text: response.answer || 'Sorry, I could not find an answer.',
        stocks: response.stocks || [],
      };
      setMessages((prev) => [...prev, aiMessage]);
    } catch (err) {
      const errorMessage = getErrorMessage(err);
      const aiErrorMessage = {
        sender: 'ai',
        text: `An error occurred: ${errorMessage}`,
        isError: true,
      };
      setMessages((prev) => [...prev, aiErrorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="ai-chat-page"
    >
      <ChatHeader />
      <div className="chat-container">
        <ChatMessages messages={messages} isLoading={isLoading} />
        <div className="chat-input-area">
          {messages.length <= 1 && !isLoading && (
            <SuggestedQuestions onQuestionClick={handleSendMessage} />
          )}
          <ChatInput onSendMessage={handleSendMessage} isLoading={isLoading} />
        </div>
      </div>
    </motion.div>
  );
};

export default AIChatPage;