import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Sparkles, MapPin, Hotel, Plane, Utensils } from 'lucide-react';
import Card from '../components/ui/Card';
import ProgressBar from '../components/ui/ProgressBar';
import * as api from '../services/api';

const statusMessages = {
  QUEUED: { label: '准备中...', icon: Sparkles, color: 'text-ink-500' },
  ANALYZING_PREFERENCES: { label: '正在分析你的旅行偏好...', icon: Sparkles, color: 'text-purple-500' },
  GENERATING_ITINERARY: { label: '正在生成每日行程...', icon: MapPin, color: 'text-warm-500' },
  FINDING_HOTELS: { label: '正在搜寻合适的住宿...', icon: Hotel, color: 'text-blue-500' },
  FINDING_TRANSPORT: { label: '正在查询交通和机票...', icon: Plane, color: 'text-green-500' },
  COMPLETED: { label: '规划完成！', icon: Sparkles, color: 'text-warm-500' },
  FAILED: { label: '规划生成失败', icon: Sparkles, color: 'text-red-500' },
};

export default function PlanningPage() {
  const { tripId } = useParams();
  const navigate = useNavigate();
  const [status, setStatus] = useState('QUEUED');
  const [progress, setProgress] = useState(0);

  const pollStatus = useCallback(async () => {
    try {
      const result = await api.getPlanStatus(tripId);
      setStatus(result.status);
      setProgress(result.progress);

      if (result.status === 'COMPLETED') {
        setTimeout(() => navigate(`/plan/result/${tripId}`), 1000);
      }
    } catch (err) {
      console.error('Poll error:', err);
    }
  }, [tripId, navigate]);

  useEffect(() => {
    // Trigger plan generation
    api.generatePlan(tripId).catch(console.error);

    // Poll for status
    const interval = setInterval(pollStatus, 1500);
    return () => clearInterval(interval);
  }, [tripId, pollStatus]);

  const currentStatus = statusMessages[status] || statusMessages.QUEUED;
  const StatusIcon = currentStatus.icon;

  return (
    <div className="max-w-lg mx-auto space-y-8 py-16 text-center">
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        className="space-y-6"
      >
        {/* Animated icon */}
        <motion.div
          animate={status !== 'COMPLETED' ? { scale: [1, 1.1, 1] } : {}}
          transition={{ repeat: Infinity, duration: 2 }}
          className="inline-flex"
        >
          <StatusIcon className={`w-16 h-16 ${currentStatus.color}`} />
        </motion.div>

        <h2 className="text-2xl font-semibold">AI 正在为你规划行程</h2>
        <p className={`text-lg ${currentStatus.color}`}>{currentStatus.label}</p>

        <ProgressBar value={progress} max={1} showPercent className="max-w-sm mx-auto" />

        {/* Loading dots */}
        {status !== 'COMPLETED' && status !== 'FAILED' && (
          <motion.div
            animate={{ opacity: [0.4, 1, 0.4] }}
            transition={{ repeat: Infinity, duration: 1.5 }}
            className="flex justify-center gap-2"
          >
            <div className="w-2 h-2 rounded-full bg-warm-400" />
            <div className="w-2 h-2 rounded-full bg-warm-300" />
            <div className="w-2 h-2 rounded-full bg-cream-300" />
          </motion.div>
        )}

        {/* Plan steps visualization */}
        <div className="grid grid-cols-3 gap-4 pt-8">
          {[{ icon: MapPin, label: '行程', key: 'GENERATING_ITINERARY' },
            { icon: Hotel, label: '住宿', key: 'FINDING_HOTELS' },
            { icon: Plane, label: '交通', key: 'FINDING_TRANSPORT' }].map(({ icon: Icon, label, key }) => {
            const stepOrder = ['QUEUED', 'ANALYZING_PREFERENCES', 'GENERATING_ITINERARY', 'FINDING_HOTELS', 'FINDING_TRANSPORT'];
            const done = stepOrder.indexOf(status) > stepOrder.indexOf(key);
            const active = status === key;
            return (
              <div key={key} className="flex flex-col items-center gap-2">
                <div className={`w-12 h-12 rounded-full flex items-center justify-center
                  ${done ? 'bg-warm-400 text-white' : active ? 'bg-warm-100 text-warm-500' : 'bg-cream-200 text-ink-400'}`}>
                  <Icon className="w-5 h-5" />
                </div>
                <span className={`text-xs ${done || active ? 'text-ink-700' : 'text-ink-400'}`}>{label}</span>
              </div>
            );
          })}
        </div>
      </motion.div>
    </div>
  );
}
