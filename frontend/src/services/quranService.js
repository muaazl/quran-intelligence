import axios from 'axios';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api', // Should ideally use import.meta.env.VITE_API_URL
});

export const quranService = {
  getSurahs: async () => {
    const { data } = await api.get('/surahs');
    return data;
  },
  getSurah: async (surahId) => {
    const { data } = await api.get(`/surahs/${surahId}`);
    return data;
  },
  getAyahWithContext: async (surahId, ayahNumber) => {
    const { data } = await api.get(`/ayahs/${surahId}/${ayahNumber}`);
    return data;
  },
  getTopics: async () => {
    const { data } = await api.get('/topics');
    return data;
  },
  getTopicDetails: async (topicId) => {
    const { data } = await api.get(`/topics/${topicId}`);
    return data;
  },
  searchQuran: async (query, limit = 10) => {
    const { data } = await api.get(`/search`, { params: { q: query, limit } });
    return data;
  },
  getSimilarAyahs: async (surahId, ayahNumber, limit = 5) => {
    const { data } = await api.get(`/similar/${surahId}/${ayahNumber}`, { params: { limit } });
    return data;
  },
  getAnalytics: async () => {
    const { data } = await api.get('/analytics/stats');
    return data;
  }
};

export default api;
