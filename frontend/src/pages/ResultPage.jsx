import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { MapPin, Calendar, Wallet, Hotel, Plane, ArrowRight, RefreshCw, Download, Users, ChevronRight, Clock, Coffee } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import ProgressBar from '../components/ui/ProgressBar';
import TimetableView from '../components/travel/TimetableView';
import MapView from '../components/travel/MapView';
import BudgetBar from '../components/travel/BudgetBar';
import WeatherBadge from '../components/travel/WeatherBadge';
import TimelineView from '../components/travel/TimelineView';
import * as api from '../services/api';
import * as fmt from '../utils/formatters';

export default function ResultPage() {
  const { tripId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [activeTab, setActiveTab] = useState('overview');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const full = await api.getTripFull(tripId);
      setData(full);
      setError(null);
    } catch (err) {
      console.error('Failed to load trip:', err);
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { loadData(); }, [tripId]);

  // Auto-refresh while planning
  useEffect(() => {
    if (!data || data.trip.status === 'PLANNING' || data.trip.status === 'DRAFT') {
      const interval = setInterval(loadData, 3000);
      return () => clearInterval(interval);
    }
  }, [data?.trip?.status]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-32">
        <div className="text-center space-y-4">
          <div className="animate-spin w-10 h-10 border-2 border-warm-400 border-t-transparent rounded-full mx-auto" />
          <p className="text-ink-500">加载行程数据...</p>
        </div>
      </div>
    );
  }

  if (error || !data || !data.trip) {
    return (
      <div className="text-center py-16 space-y-4">
        <p className="text-ink-500">未找到行程数据</p>
        <p className="text-sm text-ink-400">{error}</p>
        <Link to="/plan/new"><Button>创建新规划</Button></Link>
      </div>
    );
  }

  const { trip, day_plans = [], hotel_recommendations = [], transport_recommendations = [], preference } = data;
  const totalEstimatedCost = hotel_recommendations.reduce((s, h) => s + (h.total_price || 0), 0)
    + transport_recommendations.reduce((s, t) => s + (t.price || 0), 0);
  const spent = totalEstimatedCost > 0 ? totalEstimatedCost : (trip.total_budget * 0.3);

  const tabs = [
    { key: 'overview', label: '📋 行程概览' },
    { key: 'timetable', label: '🕐 时间表' },
    { key: 'map', label: '🗺️ 地图' },
    { key: 'hotels', label: '🏨 住宿' },
    { key: 'transport', label: '✈️ 交通' },
  ];

  // Build markers from all location-aware data
  const activityMarkers = day_plans.flatMap(dp =>
    (dp.activities || []).filter(a => a.latitude && a.longitude).map(a => ({
      lat: a.latitude, lng: a.longitude, label: a.title, type: a.activity_type, dayNumber: dp.day_number,
    }))
  );
  const hotelMarkers = (hotel_recommendations || []).filter(h => h.latitude && h.longitude).map(h => ({
    lat: h.latitude, lng: h.longitude, label: h.hotel_name, type: 'HOTEL',
  }));
  const allMarkers = [...activityMarkers, ...hotelMarkers];
  const mapCenter = allMarkers.length > 0 ? [allMarkers[0].lat, allMarkers[0].lng] : [35.86, 104.19];

  return (
    <div className="space-y-6 py-8">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-2xl font-semibold">
              {trip.status === 'PLANNING' ? '⏳' : '🗺️'} {trip.destination} 旅行规划
            </h2>
            <p className="text-ink-500 mt-1">
              {fmt.formatDate(trip.start_date)} → {fmt.formatDate(trip.end_date)} · {trip.total_days} 天
            </p>
          </div>
          <div className="flex gap-2">
            <Link to={`/plan/adjust/${tripId}`}>
              <Button variant="secondary" size="sm" icon={RefreshCw}>调整行程</Button>
            </Link>
            <Button variant="ghost" size="sm" icon={Download}>导出</Button>
          </div>
        </div>

        {/* Status badge */}
        {trip.status === 'PLANNING' && (
          <Card className="!p-4 !bg-blue-50 !border-blue-200 text-center">
            <div className="flex items-center justify-center gap-2 text-blue-700">
              <div className="animate-spin w-4 h-4 border-2 border-blue-500 border-t-transparent rounded-full" />
              <span className="font-medium">AI 正在生成你的行程...页面将自动刷新</span>
            </div>
          </Card>
        )}

        {/* Quick stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {[
            { icon: Calendar, label: '天数', value: `${trip.total_days} 天` },
            { icon: Wallet, label: '预算', value: fmt.formatCurrency(trip.total_budget) },
            { icon: MapPin, label: '出发', value: trip.departure_city },
            { icon: Users, label: '人数', value: `${trip.num_adults}成人${trip.num_children > 0 ? ` ${trip.num_children}儿童` : ''}` },
          ].map(({ icon: Icon, label, value }) => (
            <Card key={label} className="text-center !p-4">
              <Icon className="w-5 h-5 text-warm-400 mx-auto mb-1" />
              <div className="text-xs text-ink-500">{label}</div>
              <div className="font-semibold text-sm">{value}</div>
            </Card>
          ))}
        </div>

        {/* Preference summary */}
        {preference && (
          <Card className="!p-4 flex flex-wrap items-center gap-3">
            <span className="text-sm text-ink-500">你的偏好：</span>
            <Badge color="warm">{fmt.travelStyleLabel(preference.travel_style)}</Badge>
            <Badge color="neutral">{fmt.paceLabel(preference.pace)}</Badge>
            <Badge color="green">{fmt.foodStyleLabel(preference.food_style)}</Badge>
            <Badge color="blue">{fmt.accommodationLabel(preference.accommodation)}</Badge>
          </Card>
        )}
      </motion.div>

      {/* Tabs */}
      <div className="flex gap-1 bg-cream-100 p-1 rounded-button overflow-x-auto sticky top-16 z-30">
        {tabs.map((tab) => (
          <button key={tab.key} onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 rounded-button text-sm font-medium whitespace-nowrap transition-colors
              ${activeTab === tab.key ? 'bg-white shadow-sm text-ink-900' : 'text-ink-500 hover:text-ink-700'}`}>
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <AnimatePresence mode="wait">
        <motion.div key={activeTab} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.15 }}>
          {activeTab === 'overview' && <OverviewTab trip={trip} dayPlans={day_plans} totalSpent={spent} totalBudget={trip.total_budget} />}
          {activeTab === 'timetable' && <TimetableView tripId={tripId} days={trip.total_days} startDate={trip.start_date} />}
          {activeTab === 'map' && <MapTab markers={allMarkers} center={mapCenter} dayPlans={day_plans} />}
          {activeTab === 'hotels' && <HotelsTab hotels={hotel_recommendations} totalDays={trip.total_days} />}
          {activeTab === 'transport' && <TransportTab transports={transport_recommendations} />}
        </motion.div>
      </AnimatePresence>
    </div>
  );
}

// ========== Tab Components ==========

function OverviewTab({ trip, dayPlans, totalSpent, totalBudget }) {
  const hasPlanData = dayPlans.length > 0;

  return (
    <div className="space-y-6">
      <BudgetBar spent={totalSpent} total={totalBudget} />

      {!hasPlanData ? (
        <Card className="text-center py-12 space-y-4">
          <Calendar className="w-12 h-12 mx-auto text-ink-300" />
          <p className="text-ink-500">行程正在生成中...</p>
          <p className="text-sm text-ink-400">AI 正在为你规划每日行程，请稍候</p>
        </Card>
      ) : (
        <>
          <h3 className="text-lg font-semibold">每日行程概览</h3>
          <div className="grid gap-4">
            {dayPlans.map((dp) => {
              const activityCount = dp.activities?.length || 0;
              return (
                <Link key={dp.id || dp.day_number} to={`/plan/day/${trip.id}/${dp.day_number}`}>
                  <Card hover className="flex items-center gap-4 cursor-pointer">
                    <div className="w-14 h-14 rounded-full bg-cream-100 flex items-center justify-center text-warm-500 font-bold text-sm shrink-0">
                      D{dp.day_number}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="font-medium">{fmt.formatDate(dp.date)}</div>
                      <div className="flex items-center gap-3 text-sm text-ink-500 mt-0.5">
                        <span>{activityCount} 个活动</span>
                        {dp.weather_summary && (
                          <span className="flex items-center gap-1">
                            🌤️ {dp.weather_summary}
                          </span>
                        )}
                      </div>
                      {dp.activities && dp.activities.length > 0 && (
                        <div className="flex flex-wrap gap-1 mt-2">
                          {dp.activities.slice(0, 3).map((a, i) => (
                            <span key={i} className="text-xs bg-cream-100 px-2 py-0.5 rounded-full text-ink-600">
                              {fmt.activityTypeIcon(a.activity_type)} {a.title}
                            </span>
                          ))}
                          {dp.activities.length > 3 && (
                            <span className="text-xs text-ink-400">+{dp.activities.length - 3}</span>
                          )}
                        </div>
                      )}
                    </div>
                    <ArrowRight className="w-4 h-4 text-ink-400 shrink-0" />
                  </Card>
                </Link>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}

function MapTab({ markers, center, dayPlans }) {
  // Collect all activities with locations for the list below the map
  const allActivities = dayPlans.flatMap(dp =>
    (dp.activities || []).filter(a => a.location_name).map(a => ({
      ...a, dayNumber: dp.day_number,
    }))
  );

  return (
    <div className="space-y-4">
      {markers.length > 0 ? (
        <MapView markers={markers} center={center} zoom={13} height="450px" />
      ) : (
        <div className="card-base flex items-center justify-center h-[400px] text-ink-400">
          <div className="text-center">
            <div className="text-5xl mb-3">🗺️</div>
            <p>暂无位置数据</p>
            <p className="text-sm mt-1">请先生成行程规划</p>
          </div>
        </div>
      )}
      {allActivities.length > 0 && (
        <div className="space-y-2">
          <h3 className="text-sm font-medium text-ink-700">所有地点列表</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {allActivities.map((a, i) => (
              <div key={i} className="flex items-center gap-2 text-sm bg-cream-50 rounded-lg p-2.5">
                <span>{fmt.activityTypeIcon(a.activity_type)}</span>
                <span className="text-ink-700">{a.location_name}</span>
                <Badge color="neutral" className="ml-auto text-xs">D{a.dayNumber}</Badge>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function HotelsTab({ hotels, totalDays }) {
  if (!hotels || hotels.length === 0) {
    return (
      <Card className="text-center py-12 text-ink-400">
        <Hotel className="w-12 h-12 mx-auto mb-3 opacity-50" />
        <p>暂无住宿推荐</p>
        <p className="text-sm mt-1">AI 正在为你搜索合适住宿</p>
      </Card>
    );
  }

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">为你推荐的住宿 ({hotels.length} 家)</h3>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {hotels.map((h, i) => (
          <motion.div key={h.id || i} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
            <Card hover className="h-full flex flex-col">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h4 className="font-semibold">{h.hotel_name}</h4>
                  <div className="text-yellow-500 text-sm mt-0.5">
                    {'⭐'.repeat(Math.min(5, h.star_rating || 3))}
                  </div>
                </div>
                <Badge color="warm">{Math.round((h.match_score || 0) * 100)}% 匹配</Badge>
              </div>
              <p className="text-sm text-ink-500 mb-3 flex-1">{h.address}</p>
              <div className="flex flex-wrap gap-1 mb-3">
                {(h.amenities || []).slice(0, 4).map((a, j) => (
                  <span key={j} className="text-xs bg-cream-100 px-2 py-0.5 rounded-full text-ink-600">{a}</span>
                ))}
              </div>
              <div className="flex items-center justify-between pt-3 border-t border-border-light">
                <div>
                  <span className="text-lg font-bold text-warm-500">¥{h.price_per_night?.toLocaleString()}</span>
                  <span className="text-sm text-ink-400">/晚</span>
                </div>
                <span className="text-xs text-ink-400">共 ¥{h.total_price?.toLocaleString()}</span>
              </div>
              {h.booking_url && (
                <a href={h.booking_url} target="_blank" rel="noopener noreferrer"
                  className="btn-primary text-center mt-3 text-sm w-full block">
                  前往预订
                </a>
              )}
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
}

function TransportTab({ transports }) {
  if (!transports || transports.length === 0) {
    return (
      <Card className="text-center py-12 text-ink-400">
        <Plane className="w-12 h-12 mx-auto mb-3 opacity-50" />
        <p>暂无交通推荐</p>
        <p className="text-sm mt-1">AI 正在为你搜索合适交通方案</p>
      </Card>
    );
  }

  const transportIcon = { FLIGHT: '✈️', TRAIN: '🚄', DRIVE: '🚗' };

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">交通方案 ({transports.length} 种)</h3>
      <div className="grid gap-4">
        {transports.map((t, i) => (
          <motion.div key={t.id || i} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}>
            <Card hover>
              <div className="flex items-start gap-4">
                <div className="text-3xl">{transportIcon[t.transport_type] || '🚗'}</div>
                <div className="flex-1">
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-semibold">
                      {t.departure_city} → {t.arrival_city}
                    </h4>
                    <Badge color="warm">{Math.round((t.match_score || 0) * 100)}% 推荐</Badge>
                  </div>
                  <div className="grid grid-cols-2 gap-4 text-sm mb-3">
                    <div>
                      <span className="text-ink-400">出发：</span>
                      <span className="font-medium">{fmt.formatDate(t.departure_time)} {fmt.formatTime(t.departure_time)}</span>
                    </div>
                    <div>
                      <span className="text-ink-400">到达：</span>
                      <span className="font-medium">{fmt.formatDate(t.arrival_time)} {fmt.formatTime(t.arrival_time)}</span>
                    </div>
                  </div>
                  <div className="flex items-center justify-between pt-3 border-t border-border-light">
                    <span className="text-sm text-ink-500">{t.provider}</span>
                    <span className="text-lg font-bold text-warm-500">¥{t.price?.toLocaleString()}</span>
                  </div>
                  {t.booking_url && (
                    <a href={t.booking_url} target="_blank" rel="noopener noreferrer"
                      className="btn-primary text-center mt-3 text-sm w-full block">
                      前往预订
                    </a>
                  )}
                </div>
              </div>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
