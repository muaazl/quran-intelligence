// src/pages/AyahDetail.jsx
import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api';
import { ArrowLeft, BookOpen, Sparkles, Loader2 } from 'lucide-react';
import { motion } from 'framer-motion';

export default function AyahDetail() {
  const { surah_id, ayah_number } = useParams();
  
  const[context, setContext] = useState(null);
  const [similar, setSimilar] = useState([]);
  const[surahName, setSurahName] = useState("");
  const [isLoading, setIsLoading] = useState(true);

  // Re-fetch data whenever the URL parameters change
  useEffect(() => {
    const fetchDetails = async () => {
      setIsLoading(true);
      try {
        // Fetch Surah info, Ayah Context, and Similar Ayahs in parallel
        const [surahRes, contextRes, similarRes] = await Promise.all([
          api.get(`/surahs/${surah_id}`),
          api.get(`/ayahs/${surah_id}/${ayah_number}`),
          api.get(`/similar/${surah_id}/${ayah_number}`).catch(() => ({ data: { related: [] } }))
        ]);

        setSurahName(surahRes.data.surah.english_name);
        setContext(contextRes.data);
        setSimilar(similarRes.data.related);
      } catch (err) {
        console.error("Failed to fetch ayah details", err);
      } finally {
        setIsLoading(false);
      }
    };

    fetchDetails();
  }, [surah_id, ayah_number]);

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center py-32 text-slate-400">
        <Loader2 className="w-8 h-8 animate-spin mb-4 text-primary-500" />
        <p>Loading context and connections...</p>
      </div>
    );
  }

  if (!context) return <div className="text-center py-20">Ayah not found.</div>;

  const VerseBlock = ({ ayah, isMain }) => {
    if (!ayah) return null;
    return (
      <div className={`p-6 md:p-8 rounded-2xl transition-all ${
        isMain 
          ? 'bg-white shadow-md border-2 border-primary-100 relative' 
          : 'bg-slate-50 border border-slate-100 opacity-80 hover:opacity-100'
      }`}>
        {isMain && (
          <div className="absolute -top-3 left-6 bg-primary-100 text-primary-700 text-xs font-bold px-3 py-1 rounded-full">
            Target Verse
          </div>
        )}
        <div className="flex justify-between items-center mb-4 text-sm text-slate-500">
          <span>Surah {surahName}, Ayah {ayah.ayah_number}</span>
        </div>
        <div dir="rtl" className={`font-arabic text-right leading-loose text-slate-800 mb-6 ${isMain ? 'text-3xl md:text-5xl' : 'text-2xl md:text-3xl'}`}>
          {ayah.arabic_text}
        </div>
        <div className={`text-slate-600 leading-relaxed ${isMain ? 'text-lg md:text-xl border-l-4 border-primary-200 pl-4' : 'text-base'}`}>
          {ayah.translation_text}
        </div>
        {!isMain && (
          <div className="mt-4 text-right">
            <Link to={`/ayah/${ayah.surah_id}/${ayah.ayah_number}`} className="text-primary-600 text-sm font-medium hover:underline">
              Focus on this verse →
            </Link>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="max-w-6xl mx-auto py-4">
      {/* Back Button */}
      <Link to={-1} className="inline-flex items-center gap-2 text-slate-500 hover:text-slate-800 mb-8 transition-colors">
        <ArrowLeft className="w-4 h-4" /> Back to results
      </Link>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Left Column: Context Viewer */}
        <div className="lg:col-span-2 space-y-6">
          <h2 className="text-xl font-light text-slate-800 mb-4 flex items-center gap-2">
            <BookOpen className="w-5 h-5 text-primary-500" /> Reading Context
          </h2>
          
          <VerseBlock ayah={context.previous} isMain={false} />
          <motion.div initial={{ scale: 0.98 }} animate={{ scale: 1 }} transition={{ duration: 0.3 }}>
            <VerseBlock ayah={context.current} isMain={true} />
          </motion.div>
          <VerseBlock ayah={context.next} isMain={false} />
        </div>

        {/* Right Column: AI Similar Verses */}
        <div className="space-y-6">
          <h2 className="text-xl font-light text-slate-800 mb-4 flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-amber-500" /> Thematic Connections
          </h2>
          
          <div className="space-y-4">
            {similar.map((sim, idx) => (
              <motion.div 
                key={`${sim.surah_id}-${sim.ayah_number}`}
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.1 }}
              >
                <Link 
                  to={`/ayah/${sim.surah_id}/${sim.ayah_number}`}
                  className="block p-5 bg-white rounded-xl border border-slate-100 shadow-sm hover:shadow-md hover:border-primary-200 transition-all group"
                >
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-xs font-medium text-primary-600">Surah {sim.surah_id}:{sim.ayah_number}</span>
                    <span className="text-xs text-slate-400 bg-slate-50 px-2 py-1 rounded">
                      {Math.round(sim.similarity * 100)}% match
                    </span>
                  </div>
                  <p className="text-sm text-slate-600 line-clamp-3 group-hover:text-slate-800 transition-colors">
                    {sim.translation_text}
                  </p>
                </Link>
              </motion.div>
            ))}
            
            {similar.length === 0 && (
              <div className="text-sm text-slate-500 bg-slate-50 p-4 rounded-xl border border-slate-100">
                No deeply similar verses found in the index.
              </div>
            )}
          </div>
        </div>

      </div>
    </div>
  );
}