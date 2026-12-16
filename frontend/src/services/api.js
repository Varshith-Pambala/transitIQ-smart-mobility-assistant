import axios from 'axios';

const rawBaseUrl = (import.meta.env.VITE_API_BASE_URL || '').trim().replace(/\/$/, '');
const isLocalDefault =
  !rawBaseUrl ||
  rawBaseUrl === 'http://localhost:8000' ||
  rawBaseUrl === 'http://127.0.0.1:8000';

// In local Vite dev mode, use relative /api requests so Vite's proxy routes directly to 127.0.0.1:8000
// without CORS or IPv6 localhost (::1) issues. In production builds, use VITE_API_BASE_URL.
const API_BASE_URL = import.meta.env.DEV && isLocalDefault ? '' : (rawBaseUrl || 'http://127.0.0.1:8000');

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 45000, // Accommodate Render free-tier cold starts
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
    let message = 'Request failed while communicating with TransitIQ server.';
    if (error?.code === 'ECONNABORTED') {
      message = 'Request timed out. If the backend server is waking up (e.g., Render free tier), please try again in a few seconds.';
    } else if (!error?.response) {
      message = `Cannot connect to the TransitIQ backend server${API_BASE_URL ? ` (${API_BASE_URL})` : ''}. Check that the backend server is running and reachable.`;
    } else {
      const status = error.response.status;
      const detail = error.response.data?.detail;
      if (typeof detail === 'string' && detail.trim()) {
        message = detail;
      } else if (Array.isArray(detail) && detail.length > 0) {
        message = detail.map((d) => d.msg || JSON.stringify(d)).join('; ');
      } else if (status === 401) {
        message = 'Your session has expired or credentials are invalid. Please sign in again.';
      } else if (status === 403) {
        message = 'You do not have permission to perform this action.';
      } else if (status >= 500) {
        message = 'The TransitIQ server encountered an internal error. Please try again shortly.';
      } else if (error.message) {
        message = error.message;
      }
    }
    const err = new Error(message);
    err.status = error?.response?.status || 0;
    return Promise.reject(err);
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

export const geocodeAPI = {
  search: (q, limit = 8) => api.get('/api/geocode/search', { params: { q, limit } }).then((r) => r.data),
  reverse: (lat, lng) => api.get('/api/geocode/reverse', { params: { lat, lng } }).then((r) => r.data),
};

export const transportAPI = {
  metro: (q) => api.get('/api/transport/metro', { params: q ? { q } : {} }).then((r) => r.data),
  metroPlan: (from_station, to_station) =>
    api.get('/api/transport/metro/plan', { params: { from_station, to_station } }).then((r) => r.data),
  bus: (q) => api.get('/api/transport/bus', { params: q ? { q } : {} }).then((r) => r.data),
  busPlan: (from_stop, to_stop) =>
    api.get('/api/transport/bus/plan', { params: { from_stop, to_stop } }).then((r) => r.data),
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
  byCity: (city, state) => api.get('/api/petrol/by-city', { params: { city, state } }).then((r) => r.data),
  addPrice: (data) => api.post('/api/petrol/prices', data).then((r) => r.data),
};

export const trafficAPI = {
  route: (lat1, lng1, lat2, lng2) =>
    api.get('/api/traffic/route', { params: { lat1, lng1, lat2, lng2 } }).then((r) => r.data),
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
