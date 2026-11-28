import { useState, useEffect } from 'react';
import { Cloud, Sun, CloudRain, Wind } from 'lucide-react';
import Card from '../ui/Card';
import * as api from '../../services/api';

const weatherIcons = {
  sunny: Sun,
  cloudy: Cloud,
  rainy: CloudRain,
  windy: Wind,
};

export default function WeatherBadge({ city, date }) {
  const [forecast, setForecast] = useState(null);

  useEffect(() => {
    if (city) {
      api.getWeatherForecast(city, 7).then((data) => {
        if (data.forecast && data.forecast.length > 0) {
          setForecast(data.forecast[0]);
        }
      }).catch(() => {});
    }
  }, [city]);

  if (!forecast) {
    return (
      <Card className="!p-4 flex items-center gap-3">
        <Cloud className="w-5 h-5 text-ink-400" />
        <span className="text-sm text-ink-500">加载天气...</span>
      </Card>
    );
  }

  const IconComp = weatherIcons[forecast.icon] || Sun;

  return (
    <Card className="!p-4 flex items-center gap-4">
      <IconComp className="w-8 h-8 text-warm-400" />
      <div>
        <div className="font-medium">{city} · {forecast.condition}</div>
        <div className="text-sm text-ink-500">
          🌡️ {forecast.temperature_low}°C ~ {forecast.temperature_high}°C
          {' · '}💧 湿度 {forecast.humidity}%
          {' · '}🌧️ 降水概率 {forecast.precipitation_probability}%
        </div>
      </div>
    </Card>
  );
}
