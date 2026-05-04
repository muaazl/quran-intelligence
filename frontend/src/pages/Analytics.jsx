import { useState, useEffect } from 'react';
import api from '../api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { Loader2, BarChart2 } from 'lucide-react';

export default function Analytics() {
  const [data, setData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    api.get('/analytics/stats')
      .then(res => setData(res.data))
      .finally(() => setIsLoading(false));
  }, []);

  if (isLoading) return <div className="text-center py-20"><Loader2 className="w-8 h-8 animate-spin mx-auto text-primary-500" /></div>;

  return (
    <div className="max-w-4xl mx-auto py-8">
      <h1 className="text-3xl font-light text-slate-800 mb-2">Analytics Dashboard</h1>
      <p className="text-slate-500 mb-10">Data-driven insights into the Quranic text.</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
          <p className="text-slate-500 text-sm">Total Verses Indexed</p>
          <p className="text-4xl font-light text-primary-600">{data.total_verses.toLocaleString()}</p>
        </div>
        <div className="bg-white p-6 rounded-2xl shadow-sm border border-slate-100">
          <p className="text-slate-500 text-sm">Analysis</p>
          <p className="text-xl font-medium text-slate-800">Frequent Concepts</p>
        </div>
      </div>

      <div className="bg-white p-8 rounded-2xl shadow-sm border border-slate-100">
        <h2 className="text-lg font-medium text-slate-800 mb-6 flex items-center gap-2">
          <BarChart2 className="w-5 h-5 text-primary-500" /> Most Frequent Words
        </h2>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.word_frequency} layout="vertical" margin={{ left: 20 }}>
              <XAxis type="number" hide />
              <YAxis dataKey="word" type="category" width={100} tick={{fill: '#64748b'}} />
              <Tooltip cursor={{fill: '#f1f5f9'}} />
              <Bar dataKey="count" fill="#0284c7" radius={[0, 4, 4, 0]} barSize={30} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}