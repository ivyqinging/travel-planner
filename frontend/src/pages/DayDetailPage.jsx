import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowLeft, Clock, MapPin, Coffee, Navigation } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import MapView from '../components/travel/MapView';
import WeatherBadge from '../components/travel/WeatherBadge';
import * as api from '../services/api';
import * as fmt from '../utils/formatters';

export default function DayDetailPage() {
  const { tripId, day } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const dayNum = parseInt(day, 10);

  useEffect(() => {
    api.getTripFull(tripId)
      .then((d) => { setData(d); setLoading(false); })
      .catch(() => setLoading(false));
  }, [tripId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-32">
        <div className="animate-spin w-8 h-8 border-2 border-warm-400 border-t-transparent rounded-full" />
      </div>
    );
  }

  const currentDay = data
    ? (data.day_plans || []).find((dp) => dp.day_number === dayNum)
    : null;

  const activities = currentDay?.activities || [];
  const trip = data?.trip;

  // Build markers from activities for this day
  const markers = activities
    .filter((a) => a.latitude && a.longitude)
    .map((a) => ({
      lat: a.latitude,
      lng: a.longitude,
      label: a.title,
      type: a.activity_type,
    }));

  // Build route polylines between consecutive marker positions
  const polylines = [];
  const coords = markers.map((m) => [m.lat, m.lng]);
  for (let i = 0; i < coords.length - 1; i++) {
    polylines.push({
      positions: [coords[i], coords[i + 1]],
      color: '#D4A574',
      dashed: false,
    });
  }

  // Stats
  const totalCost = activities.reduce((s, a) => s + (a.estimated_cost || 0), 0);
  const sightCount = activities.filter((a) => a.activity_type === 'SIGHTSEEING').length;
  const diningCount = activities.filter((a) => a.activity_type === 'DINING').length;

  // Fallback: if no data or no activities for this day
  if (!currentDay || activities.length === 0) {
    return (
      <div className="text-center py-16 space-y-4">
        <p className="text-ink-500">
          {currentDay ? '该日暂无行程数据' : `未找到第 ${dayNum} 天行程`}
        </p>
        <Link to={`/plan/result/${tripId}`}>
          <Button variant="secondary">返回总览</Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6 py-8">
      {/* Back nav + header */}
      <div className="flex items-center gap-4">
        <Link to={`/plan/result/${tripId}`}>
          <Button variant="ghost" size="sm" icon={ArrowLeft}>返回总览</Button>
        </Link>
        <div>
          <h2 className="text-xl font-semibold">第 {dayNum} 天</h2>
          <p className="text-sm text-ink-500">
            {fmt.formatDate(currentDay.date)}
            {trip && ` · ${trip.destination}`}
          </p>
        </div>
      </div>

      {/* Weather */}
      {currentDay.weather_summary && (
        <WeatherBadge
          summary={currentDay.weather_summary}
          high={currentDay.temperature_high}
          low={currentDay.temperature_low}
        />
      )}

      {/* Backup plan */}
      {currentDay.backup_plan && (
        <Card className="!p-4 !bg-blue-50 !border-blue-200 text-sm text-blue-700">
          🌧️ 天气备选方案：{currentDay.backup_plan}
        </Card>
      )}

      {/* Quick stats */}
      <div className="grid grid-cols-3 gap-3">
        {[
          { icon: MapPin, label: '活动', value: `${activities.length} 个` },
          { icon: Coffee, label: '景点/购物', value: `${sightCount} 个` },
          { icon: Clock, label: '预估花费', value: fmt.formatCurrency(totalCost) },
        ].map(({ icon: Icon, label, value }) => (
          <Card key={label} className="text-center !p-3">
            <Icon className="w-4 h-4 text-warm-400 mx-auto mb-1" />
            <div className="text-xs text-ink-500">{label}</div>
            <div className="font-semibold text-sm">{value}</div>
          </Card>
        ))}
      </div>

      {/* Map with route */}
      <div>
        <h3 className="text-sm font-medium text-ink-700 mb-3 flex items-center gap-2">
          <Navigation className="w-4 h-4 text-warm-400" />
          当日路线地图
        </h3>
        {markers.length > 0 ? (
          <MapView
            markers={markers}
            polylines={polylines}
            height="400px"
          />
        ) : (
          <Card className="text-center py-12 text-ink-400">
            <div className="text-5xl mb-3">🗺️</div>
            <p>暂无位置数据</p>
          </Card>
        )}
      </div>

      {/* Timeline */}
      <div>
        <h3 className="text-sm font-medium text-ink-700 mb-4">详细时间线</h3>
        <div className="relative pl-6 border-l-2 border-cream-200 space-y-5">
          {activities.map((act, i) => (
            <motion.div
              key={act.id || i}
              initial={{ opacity: 0, x: -8 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.05 }}
              className="relative"
            >
              {/* Dot */}
              <div
                className={`absolute -left-[29px] top-1.5 w-3 h-3 rounded-full border-2 border-white ${
                  act.activity_type === 'SIGHTSEEING' ? 'bg-red-400' :
                  act.activity_type === 'DINING' ? 'bg-orange-400' :
                  act.activity_type === 'REST' ? 'bg-green-400' :
                  act.activity_type === 'TRANSPORT' ? 'bg-blue-400' :
                  'bg-violet-400'
                }`}
              />

              <Card className="!p-4">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <Badge color="neutral" className="text-xs">
                        {fmt.activityTypeIcon(act.activity_type)} {fmt.activityTypeLabel(act.activity_type)}
                      </Badge>
                      <span className="text-sm text-ink-500">
                        {fmt.formatTime(act.start_time)} - {fmt.formatTime(act.end_time)}
                      </span>
                    </div>
                    <h4 className="font-medium text-ink-900">{act.title}</h4>
                    {act.description && (
                      <p className="text-sm text-ink-500 mt-1">{act.description}</p>
                    )}
                    {act.location_name && (
                      <p className="text-xs text-ink-400 mt-2 flex items-center gap-1">
                        <MapPin className="w-3 h-3" />
                        {act.location_name}
                        {act.address && ` · ${act.address}`}
                      </p>
                    )}
                  </div>
                  {act.estimated_cost > 0 && (
                    <span className="text-sm font-medium text-warm-500 shrink-0">
                      ¥{act.estimated_cost.toLocaleString()}
                    </span>
                  )}
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}
