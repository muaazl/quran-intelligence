// src/components/LoadingScreen.jsx
import React from 'react';
import { motion } from 'framer-motion';
import { BookOpen } from 'lucide-react';

export default function LoadingScreen() {
  return (
    <div className="fixed inset-0 bg-slate-50 flex flex-col items-center justify-center z-50">
      <motion.div
        initial={{ opacity: 0, scale: 0.8 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.8, ease: "easeOut" }}
        className="flex flex-col items-center"
      >
        <motion.div
          animate={{ y: [0, -10, 0] }}
          transition={{ repeat: Infinity, duration: 3, ease: "easeInOut" }}
        >
          <BookOpen className="w-16 h-16 text-primary-600 mb-6" />
        </motion.div>
        
        <h1 className="text-2xl font-light tracking-widest text-slate-800 uppercase">
          Quran Intelligence
        </h1>
        
        <motion.div 
          className="w-48 h-0.5 bg-slate-200 mt-6 rounded-full overflow-hidden"
        >
          <motion.div
            className="h-full bg-primary-500"
            initial={{ width: "0%" }}
            animate={{ width: "100%" }}
            transition={{ duration: 2, ease: "easeInOut" }}
          />
        </motion.div>
      </motion.div>
    </div>
  );
}