import React, { useState } from 'react';
import { Send } from 'lucide-react';

const ChatInput = ({ onSendMessage, isLoading }) => {
  const [input, setInput] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !isLoading) {
      onSendMessage(input);
      setInput('');
    }
  };

  return (
    <form onSubmit={handleSubmit} className="chat-input-form">
      <input
        type="text"
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="Ask anything about stocks..."
        className="chat-input"
        disabled={isLoading}
      />
      <button type="submit" className="send-button" disabled={isLoading} aria-label="Send Message">
        <Send className="w-5 h-5" />
      </button>
    </form>
  );
};

export default ChatInput;