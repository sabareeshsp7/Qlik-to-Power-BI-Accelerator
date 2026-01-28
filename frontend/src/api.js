import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

export const validateModel = (script) => 
  axios.post(`${API_BASE}/dax/validate`, { script });

export const convertDax = (expression) => 
  axios.post(`${API_BASE}/dax/convert`, { expression });

export const batchConvertDax = (csv_content) => 
  axios.post(`${API_BASE}/dax/batch`, { csv_content });

export const convertBackend = (script, mode) => 
  axios.post(`${API_BASE}/backend/convert`, { script, mode });

export const convertViz = (formData) => 
  axios.post(`${API_BASE}/viz/convert`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
