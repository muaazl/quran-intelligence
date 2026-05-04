import { useState, useEffect } from 'react';
import api from '../api';
import { Search as SearchIcon, Loader2, BookOpen } from 'lucide-react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';

export default function Search() {
  const [query, setQuery] = useState('');
  const[results, setResults] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const[hasSearched, setHasSearched] = useState(false);
  const [surahs, setSurahs] = useState({});

  // Fetch Surah names on mount so we can map surah_id to real names
  useEffect(() => {
    api.get('/surahs')
      .then(res => {
        const surahMap = {};
        res.data.surahs.forEach(s => {
          surahMap[s.id] = s.english_name;
        });
        setSurahs(surahMap);
      })
      .catch(err => console.error("Failed to load surahs", err));
  },[]);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setIsLoading(true);
    setHasSearched(true);
    
    try {
      const res = await api.get('/search', { params: { q: query, limit: 10 } });
      setResults(res.data.results);
    } catch (err) {
      console.error(err);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-8">
      {/* Search Header */}
      <div className="text-center mb-10">
        <h1 className="text-3xl font-light text-slate-800 mb-4">Semantic Search</h1>
        <p className="text-slate-500 mb-8 text-sm sm:text-base">
          Search the Quran by meaning, concept, or feeling. Try "hardship and patience" or "mercy".
        </p>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="relative max-w-2xl mx-auto">
          <div className="relative flex items-center">
            <SearchIcon className="absolute left-4 text-slate-400 w-5 h-5" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="What are you looking for?"
              className="w-full pl-12 pr-4 py-4 rounded-2xl border border-slate-200 bg-white shadow-sm focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent text-lg transition-all"
            />
            <button
              type="submit"
              disabled={isLoading}
              className="absolute right-3 bg-primary-600 hover:bg-primary-700 text-white px-6 py-2 rounded-xl text-sm font-medium transition-colors disabled:opacity-50"
            >
              {isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : "Search"}
            </button>
          </div>
        </form>
      </div>

      {/* Results Section */}
      <div className="space-y-6">
        {isLoading && (
          <div className="text-center py-20 text-slate-400 flex flex-col items-center">
            <Loader2 className="w-8 h-8 animate-spin mb-4 text-primary-500" />
            <p>Consulting the vector index...</p>
          </div>
        )}

        {!isLoading && hasSearched && results.length === 0 && (
          <div className="text-center py-20 text-slate-400">
            <p>No highly relevant results found. Try rephrasing your query.</p>
          </div>
        )}

        {!isLoading && results.map((result, idx) => (
          <motion.div
            key={`${result.surah_id}-${result.ayah_number}`}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.05 }}
            className="bg-white rounded-2xl p-6 md:p-8 shadow-sm border border-slate-100 hover:shadow-md transition-shadow relative overflow-hidden flex flex-col"
          >
            {/* Meta Info */}
            <div className="flex justify-between items-center mb-6 border-b border-slate-100 pb-4">
              <div className="flex items-center gap-2 text-primary-600 font-medium">
                <BookOpen className="w-4 h-4" />
                <span>Surah {surahs[result.surah_id] || result.surah_id}, Ayah {result.ayah_number}</span>
              </div>
              <div className="text-xs font-medium bg-slate-100 text-slate-500 px-3 py-1 rounded-full">
                Score: {Math.round(result.relevance_score * 100)}%
              </div>
            </div>

            {/* Arabic Text */}
            <div dir="rtl" className="font-arabic text-2xl md:text-4xl leading-loose text-slate-800 mb-6 text-right">
              {result.arabic_text}
            </div>

            {/* English Translation */}
            <div className="text-slate-600 leading-relaxed text-base md:text-lg border-l-4 border-primary-100 pl-4 mb-6">
              {result.translation_text}
            </div>
            
            {/* View Context Button */}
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