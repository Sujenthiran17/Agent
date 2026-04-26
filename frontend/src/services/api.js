import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
});

export const getStatus = () => api.get('/status');

export const extractDocument = (file) => {
  const formData = new FormData();
  formData.append('file', file);
  return api.post('/extract', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
};

export const generatePlan = (data) => api.post('/plan', data);

export const generateFlashcards = (data) => api.post('/flashcards', data);

export const generateQuiz = (data) => api.post('/quiz', data);

export const chatWithNotes = (data) => api.post('/chat', data);

export default api;
