import axios from 'axios';
import { Story, Category, IdeaResponse } from './types';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const generateStory = async (prompt: string): Promise<Story> => {
  const response = await api.post<Story>('/api/generate-story', { prompt });
  return response.data;
};

export const generateIdeas = async (category: string): Promise<string[]> => {
  const response = await api.post<IdeaResponse>('/api/generate-ideas', { category });
  return response.data.ideas;
};

export const getCategories = async (): Promise<Category[]> => {
  const response = await api.get<{ categories: Category[] }>('/api/categories');
  return response.data.categories;
};

export default api;

