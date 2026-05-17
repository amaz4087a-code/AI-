import { useState, useEffect, useCallback } from 'react';
import type { WeatherData } from '../types';
import { getCurrentWeather, getForecast } from '../api/weather';

interface WeatherState {
  current: WeatherData | null;
  forecast: WeatherData[];
  loading: boolean;
  error: string | null;
}

export function useWeather(city: string) {
  const [state, setState] = useState<WeatherState>({
    current: null,
    forecast: [],
    loading: false,
    error: null,
  });

  const fetchWeather = useCallback(async () => {
    if (!city) return;
    setState((s) => ({ ...s, loading: true, error: null }));
    try {
      const [current, forecast] = await Promise.all([
        getCurrentWeather(city),
        getForecast(city, 3),
      ]);
      setState({
        current: current.data ?? null,
        forecast: forecast.data,
        loading: false,
        error: null,
      });
    } catch (err) {
      setState((s) => ({
        ...s,
        loading: false,
        error: err instanceof Error ? err.message : '加载失败',
      }));
    }
  }, [city]);

  useEffect(() => {
    let cancelled = false;
    fetchWeather().then(() => {
      if (cancelled) setState((s) => ({ ...s, loading: false }));
    });
    return () => { cancelled = true; };
  }, [fetchWeather]);

  return { ...state, refetch: fetchWeather };
}
