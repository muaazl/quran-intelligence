// src/pages/TopicDetail.jsx
import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api';
import { ArrowLeft, BookOpen, Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';

export default function TopicDetail() {
  const { topic_id } = useParams();
  const [topicData, setTopicData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    api.get(`/topics/${topic_id}`)
      .then(res => setTopicData(res.data))
      .catch(err => console.error("Failed to load topic details", err))
      .finally(() => setIsLoading(false));
  },[topic_id]);

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center py-32 text-slate-400">
        <Loader2 className="w-8 h-8 animate-spin mb-4 text-primary-500" />
        <p>Gathering verses for this topic...</p>
      </div>
    );
  }

  if (!topicData) return <div className="text-center py-20">Topic not found.</div>;

  return (
    <div className="max-w-4xl mx-auto py-8">
      <Link to="/topics" className="inline-flex items-center gap-2 text-slate-500 hover:text-slate-800 mb-8 transition-colors">
        <ArrowLeft className="w-4 h-4" /> Back to Topics
      </Link>

      <div className="bg-primary-50 rounded-3xl p-8 md:p-12 mb-10 text-center border border-primary-100">
        <div className="text-5xl mb-4">{topicData.topic.icon}</div>
        <h1 className="text-3xl md:text-4xl font-light text-slate-800 mb-4">{topicData.topic.name}</h1>
        <p className="text-lg text-slate-600 max-w-2xl mx-auto">{topicData.topic.description}</p>
      </div>

      <div className="space-y-6">
        {topicData.ayahs.map((result, idx) => (
          <motion.div
            key={`${result.surah_id}-${result.ayah_number}`}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.05 }}
            className="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-slate-100"
          >
            <div className="flex justify-between items-center mb-6 border-b border-slate-100 pb-4">
              <div className="flex items-center gap-2 text-primary-600 font-medium">
                <BookOpen className="w-4 h-4" />
                <span>Surah {result.surah_id}, Ayah {result.ayah_number}</span>
              </div>
            </div>

            <div dir="rtl" className="font-arabic text-2xl md:text-4xl leading-loose text-slate-800 mb-6 text-right">
              {result.arabic_text}
            </div>

            <div className="text-slate-600 leading-relaxed text-base md:text-lg border-l-4 border-primary-100 pl-4 mb-6">
              {result.translation_text}
            </div>

            <div className="mt-auto text-right border-t border-slate-50 pt-4">
               <Link to={`/ayah/${result.surah_id}/${result.ayah_number}`} className="inline-flex items-center gap-1 text-sm font-medium text-primary-600 hover:text-primary-800 transition-colors">
                  Read Context & Connections →
               </Link>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}