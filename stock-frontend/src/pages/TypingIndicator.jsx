import React from 'react';
import { motion } from 'framer-motion';
import { Bot } from 'lucide-react';

const TypingIndicator = () => (
  <div className="flex items-end gap-3 my-4">
    <div className="flex-shrink-0 w-8 h-8 bg-gray-200 dark:bg-gray-700 rounded-full flex items-center justify-center">
      <Bot className="w-5 h-5 text-gray-600 dark:text-gray-300" />
    </div>
    <div className="p-3 rounded-lg bg-white dark:bg-gray-800 shadow-md flex items-center space-x-1.5">
      {[0, 1, 2].map((i) => (
        <motion.div key={i} className="w-2 h-2 bg-gray-400 rounded-full"
          animate={{ y: [0, -4, 0] }}
          transition={{ duration: 0.8, repeat: Infinity, delay: i * 0.1 }}
        />
      ))}
    </div>
  </div>
);

export default TypingIndicator;