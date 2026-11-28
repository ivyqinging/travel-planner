import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Calendar, MapPin, ArrowRight, Trash2, Plus } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Badge from '../components/ui/Badge';
import * as api from '../services/api';
import * as fmt from '../utils/formatters';
import { Link as RouterLink } from 'react-router-dom';

const statusMap = {
  DRAFT: { label: '草稿', color: 'neutral' },
  PLANNING: { label: '规划中', color: 'blue' },
  CONFIRMED: { label: '已确认', color: 'green' },
  IN_PROGRESS: { label: '旅行中', color: 'warm' },
  COMPLETED: { label: '已完成', color: 'neutral' },
};

export default function HistoryPage() {
  const [trips, setTrips] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.listTrips().then((data) => {
      setTrips(data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  const handleDelete = async (id) => {
    if (!confirm('确定要删除这条记录吗？')) return;
    try {
      await api.deleteTrip(id);
      setTrips((t) => t.filter((tr) => tr.id !== id));
    } catch (err) {
      console.error('Delete failed:', err);
    }
  };

  return (
    <div className="space-y-8 py-8">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-semibold">历史记录</h2>
          <p className="text-ink-500 mt-1">你的旅行规划历史</p>
        </div>
        <Link to="/plan/new">
          <Button icon={Plus}>新建规划</Button>
        </Link>
      </div>

      {loading ? (
        <div className="text-center py-16 text-ink-500">加载中...</div>
      ) : trips.length === 0 ? (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
          <Card className="text-center py-16 space-y-4">
            <Calendar className="w-16 h-16 mx-auto text-ink-300" />
            <h3 className="text-lg font-medium text-ink-700">还没有旅行记录</h3>
            <p className="text-ink-500">开始你的第一次 AI 旅行规划吧！</p>
            <Link to="/quiz">
              <Button>开始规划</Button>
            </Link>
          </Card>
        </motion.div>
      ) : (
        <div className="grid gap-4">
          {trips.map((trip, i) => (
            <motion.div
              key={trip.id}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.05 }}
            >
              <Card hover className="flex items-center gap-4">
                <div className="w-12 h-12 rounded-full bg-cream-100 flex items-center justify-center text-2xl shrink-0">
                  🗺️
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-medium">{trip.destination}</span>
                    <Badge color={statusMap[trip.status]?.color || 'neutral'}>
                      {statusMap[trip.status]?.label || trip.status}
                    </Badge>
                  </div>
                  <div className="flex items-center gap-4 text-sm text-ink-500">
                    <span className="flex items-center gap-1">
                      <Calendar className="w-3.5 h-3.5" />
                      {fmt.formatDate(trip.start_date)} - {fmt.formatDate(trip.end_date)}
                    </span>
                    <span>{trip.total_days} 天</span>
                    <span>{fmt.formatCurrency(trip.total_budget)}</span>
                  </div>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  {trip.status === 'CONFIRMED' && (
                    <Link to={`/plan/result/${trip.id}`}>
                      <Button variant="ghost" size="sm" icon={ArrowRight}>查看</Button>
                    </Link>
                  )}
                  <button
                    onClick={() => handleDelete(trip.id)}
                    className="p-2 text-ink-400 hover:text-red-500 transition-colors"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </Card>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
}
