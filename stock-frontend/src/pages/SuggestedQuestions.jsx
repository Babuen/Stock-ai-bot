import React from 'react';
import { TrendingUp, GitCompare, Landmark } from 'lucide-react';

const suggestions = [
  { text: 'Analyze TCS', icon: <TrendingUp className="w-4 h-4" /> },
  { text: 'Compare TCS vs Infosys', icon: <GitCompare className="w-4 h-4" /> },
  { text: 'Best Banking Stocks', icon: <Landmark className="w-4 h-4" /> },
];

const SuggestedQuestions = ({ onQuestionClick }) => {
  return (
    <div className="mb-4">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {suggestions.map((q, i) => (
          <button
            key={i}
            onClick={() => onQuestionClick(q.text)}
            className="flex items-center justify-center gap-2 text-sm p-3 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            {q.icon}
            <span>{q.text}</span>
          </button>
        ))}
      </div>
    </div>
  );
};

export default SuggestedQuestions;