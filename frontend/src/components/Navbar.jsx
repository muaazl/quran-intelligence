// src/components/Navbar.jsx
import { Link } from 'react-router-dom';
import { BookOpen, Search, BarChart2, Library } from 'lucide-react';

export default function Navbar() {
  return (
    <nav className="bg-white border-b border-slate-200 sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link to="/" className="flex items-center gap-2">
              <BookOpen className="w-6 h-6 text-primary-600" />
              <span className="font-semibold text-lg tracking-tight">Quran AI</span>
            </Link>
          </div>
          <div className="flex items-center space-x-6">
            <Link to="/search" className="text-slate-500 hover:text-primary-600 flex items-center gap-1 text-sm font-medium transition-colors">
              <Search className="w-4 h-4" /> Search
            </Link>
            <Link to="/topics" className="text-slate-500 hover:text-primary-600 flex items-center gap-1 text-sm font-medium transition-colors">
              <Library className="w-4 h-4" /> Topics
            </Link>
            <Link to="/analytics" className="text-slate-500 hover:text-primary-600 flex items-center gap-1 text-sm font-medium transition-colors">
              <BarChart2 className="w-4 h-4" /> Analytics
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}