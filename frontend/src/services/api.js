import axios from 'axios';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '');

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('transitiq_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error?.response?.data?.detail ||
      error?.message ||
      'Network error while communicating with TransitIQ server.';
    return Promise.reject(new Error(typeof message === 'string' ? message : JSON.stringify(message)));
  }
);

export const authAPI = {
  register: (data) => api.post('/api/auth/register', data).then((r) => r.data),
  login: (data) => api.post('/api/auth/login', data).then((r) => r.data),
  me: () => api.get('/api/auth/me').then((r) => r.data),
  updateMe: (data) => api.put('/api/auth/me', data).then((r) => r.data),
};

export const locationAPI = {
  list: (params) => api.get('/api/locations', { params }).then((r) => r.data),
  search: (q) => api.get('/api/locations/search', { params: { q } }).then((r) => r.data),
};

export const transportAPI = {
  metro: () => api.get('/api/transport/metro').then((r) => r.data),
  bus: () => api.get('/api/transport/bus').then((r) => r.data),
  bikes: () => api.get('/api/transport/bikes').then((r) => r.data),
};

export const journeyAPI = {
  search: (data) => api.post('/api/journeys/search', data).then((r) => r.data),
  detail: (id) => api.get(`/api/journeys/${id}`).then((r) => r.data),
};

export const bikeAPI = {
  models: (q) => api.get('/api/bike/models', { params: q ? { q } : {} }).then((r) => r.data),
  createModel: (data) => api.post('/api/bike/models', data).then((r) => r.data),
  calculate: (data) => api.post('/api/bike/calculate', data).then((r) => r.data),
};

export const petrolAPI = {
  prices: (params) => api.get('/api/petrol/prices', { params }).then((r) => r.data),
  addPrice: (data) => api.post('/api/petrol/prices', data).then((r) => r.data),
};

export const budgetAPI = {
  get: () => api.get('/api/budget').then((r) => r.data),
  upsert: (data) => api.post('/api/budget', data).then((r) => r.data),
  summary: () => api.get('/api/budget/summary').then((r) => r.data),
};

export const expenseAPI = {
  list: (params) => api.get('/api/expenses', { params }).then((r) => r.data),
  create: (data) => api.post('/api/expenses', data).then((r) => r.data),
  remove: (id) => api.delete(`/api/expenses/${id}`),
};

export const historyAPI = {
  list: (params) => api.get('/api/history', { params }).then((r) => r.data),
  remove: (id) => api.delete(`/api/history/${id}`),
};

export const favouritesAPI = {
  list: () => api.get('/api/favourites').then((r) => r.data),
  create: (data) => api.post('/api/favourites', data).then((r) => r.data),
  remove: (id) => api.delete(`/api/favourites/${id}`),
};

export const preferencesAPI = {
  get: () => api.get('/api/preferences').then((r) => r.data),
  update: (data) => api.put('/api/preferences', data).then((r) => r.data),
  updateLanguage: (preferred_language) =>
    api.put('/api/preferences/language', { preferred_language }).then((r) => r.data),
};

export default api;
