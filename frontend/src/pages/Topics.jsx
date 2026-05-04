// src/pages/Topics.jsx
import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import api from '../api';
import { Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';

export default function Topics() {
  const [topics, setTopics] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    api.get('/topics')
      .then(res => setTopics(res.data.topics))
      .catch(err => console.error("Failed to load topics", err))
      .finally(() => setIsLoading(false));
  },[]);

  if (isLoading) {
    return (
      <div className="flex justify-center py-32 text-slate-400">
        <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto py-8">
      <div className="text-center mb-12">
        <h1 className="text-3xl font-light text-slate-800 mb-4">Topic Explorer</h1>
        <p className="text-slate-500">Browse the Quran systematically through interconnected themes and concepts.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {topics.map((topic, idx) => (
          <motion.div
            key={topic.id}
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.1 }}
          >
            <Link 
              to={`/topic/${topic.id}`}
              className="block bg-white p-6 rounded-2xl shadow-sm border border-slate-100 hover:shadow-md hover:border-primary-200 transition-all group h-full"
            >
              <div className="text-4xl mb-4 group-hover:scale-110 transition-transform origin-left">{topic.icon}</div>
              <h2 className="text-xl font-medium text-slate-800 mb-2">{topic.name}</h2>
              <p className="text-slate-500 text-sm leading-relaxed">{topic.description}</p>
            </Link>
          </motion.div>
        ))}
      </div>
    </div>
  );
}