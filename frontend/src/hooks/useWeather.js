import { useState, useEffect, useCallback } from 'react';
import * as api from '../services/api';

/**
 * Hook for fetching and caching weather data.
 */
export default function useWeather(city, days = 7) {
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchWeather = useCallback(async () => {
    if (!city) return;
    setLoading(true);
    setError(null);
    try {
      const data = await api.getWeatherForecast(city, days);
      setForecast(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [city, days]);

  useEffect(() => {
    fetchWeather();
  }, [fetchWeather]);

  return { forecast, loading, error, refetch: fetchWeather };
}
