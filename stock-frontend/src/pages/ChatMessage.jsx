import React from 'react';
import { motion } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Bot, User } from 'lucide-react';

const ChatMessage = ({ message }) => {
  const { sender, text, isError } = message;
  const isUser = sender === 'user';

  const containerVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.3 } },
  };

  return (
    <motion.div
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className={`chat-message ${isUser ? 'user-message' : 'ai-message'}`}
    >
      {!isUser && (
        <div className="avatar">
          <Bot />
        </div>
      )}

      <div className={`message-bubble ${isError ? 'error' : ''}`}>
        <div className="prose prose-sm dark:prose-invert max-w-none">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {text}
          </ReactMarkdown>
        </div>
      </div>

      {isUser && (
        <div className="avatar">
          <User />
        </div>
      )}
    </motion.div>
  );
};

export default ChatMessage;