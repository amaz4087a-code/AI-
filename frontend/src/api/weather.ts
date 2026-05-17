import apiClient from './client';
import type { WeatherData } from '../types';

export async function getCurrentWeather(city: string): Promise<{ city: string; data: WeatherData | null }> {
  const res = await apiClient.get('/weather/current', { params: { city } });
  return res.data;
}

export async function getForecast(city: string, days = 3): Promise<{ city: string; data: WeatherData[] }> {
  const res = await apiClient.get('/weather/forecast', { params: { city, days } });
  return res.data;
}

export async function getHistory(city: string, start: string, end: string): Promise<{ city: string; data: WeatherData[] }> {
  const res = await apiClient.get('/weather/history', { params: { city, start, end } });
  return res.data;
}

export async function searchCities(keyword = ''): Promise<{ cities: string[] }> {
  const res = await apiClient.get('/weather/cities', { params: { keyword } });
  return res.data;
}

export async function getProvinces(): Promise<{ provinces: string[] }> {
  const res = await apiClient.get('/weather/provinces');
  return res.data;
}

export async function getLiveWeather(city: string): Promise<{
  city: string;
  current: WeatherData;
  forecast: WeatherData[];
}> {
  const res = await apiClient.get('/weather/live', { params: { city } });
  return res.data;
}
