import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Bot, X } from 'lucide-react';

const ChatHeader = () => {
  const navigate = useNavigate();

  const handleClose = () => {
    // Check if there's a history to go back to.
    // The `key` property on location state is 'default' on the first entry.
    if (window.history.state && window.history.state.idx > 0) {
      navigate(-1);
    } else {
      navigate('/', { replace: true }); // Fallback to home
    }
  };

  return (
    <header className="chat-header">
      <div className="chat-header-title">
        <Bot className="chat-header-icon" />
        <div>
          <h1>MarketPulse AI</h1>
          <p>Ask anything about stocks and investing</p>
        </div>
      </div>
      <button onClick={handleClose} className="chat-header-close-button" aria-label="Close Chat">
        <X />
      </button>
    </header>
  );
};

export default ChatHeader;