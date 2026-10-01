import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';

import { lazy, Suspense } from 'react';
import LoadingScreen from './components/LoadingScreen';
import Navbar from './components/Navbar';

const Search = lazy(() => import('./pages/Search'));
const AyahDetail = lazy(() => import('./pages/AyahDetail'));
const Topics = lazy(() => import('./pages/Topics'));
const TopicDetail = lazy(() => import('./pages/TopicDetail'));
const Analytics = lazy(() => import('./pages/Analytics'));

// Dummy page components for Phase 3 (We will build these out in Phase 4)
const Home = () => (
  <div className="p-8 text-center mt-20">
    <h1 className="text-4xl font-light text-slate-800">Explore the Quran</h1>
    <p className="mt-4 text-slate-500">Discover meaning, topics, and textual patterns through AI.</p>
  </div>
);

export default function App() {
  const [isLoading, setIsLoading] = useState(true);

  // Show loading screen for 2.5 seconds
  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 2500);
    return () => clearTimeout(timer);
  },[]);

  return (
    <Router>
      <AnimatePresence mode="wait">
        {isLoading ? (
          <motion.div
            key="loader"
            className="fixed inset-0 z-50" // <-- This fixes the layout collapse glitch
            exit={{ opacity: 0 }}          // <-- Removed the 'y: -20' to prevent jumping
            transition={{ duration: 0.5, ease: "easeInOut" }}
          >
            <LoadingScreen />
          </motion.div>
        ) : (
          <motion.div
            key="content"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, ease: "easeOut" }}
            className="min-h-screen flex flex-col bg-slate-50"
          >
            <Navbar />
            <main className="flex-grow max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
              <Suspense fallback={<LoadingScreen />}>
                <Routes>
                  <Route path="/" element={<Home />} />
                  <Route path="/search" element={<Search />} />
                  <Route path="/topics" element={<Topics />} />
                  <Route path="/topic/:topic_id" element={<TopicDetail />} />
                  <Route path="/analytics" element={<Analytics />} />
                  <Route path="/ayah/:surah_id/:ayah_number" element={<AyahDetail />} />
                  <Route path="/analytics" element={<Analytics />} />
                </Routes>
              </Suspense>
            </main>
          </motion.div>
        )}
      </AnimatePresence>
    </Router>
  );
}