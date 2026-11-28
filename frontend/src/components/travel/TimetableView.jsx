import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Clock, Calendar } from 'lucide-react';
import Card from '../ui/Card';
import * as api from '../../services/api';
import * as fmt from '../../utils/formatters';

/**
 * Course-schedule-like timetable view.
 * Loads real data from API and displays activities in a time-slot grid.
 */
export default function TimetableView({ tripId, days = 3, startDate }) {
  const [dayPlans, setDayPlans] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!tripId) return;
    api.getTripFull(tripId)
      .then((d) => {
        setDayPlans(d.day_plans || []);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [tripId]);

  if (loading) {
    return (
      <div className="text-center py-12 text-ink-400">
        <div className="animate-spin w-6 h-6 border-2 border-warm-400 border-t-transparent rounded-full mx-auto mb-2" />
        加载时间表...
      </div>
    );
  }

  if (dayPlans.length === 0) {
    return (
      <Card className="text-center py-12 text-ink-400">
        <Calendar className="w-10 h-10 mx-auto mb-2 opacity-50" />
        <p>暂无行程数据</p>
        <p className="text-sm mt-1">请先生成旅行规划</p>
      </Card>
    );
  }

  // Build time slots from 06:00 to 22:00
  const timeSlots = [];
  for (let h = 6; h <= 22; h++) {
    timeSlots.push(`${h.toString().padStart(2, '0')}:00`);
  }

  // Map activities to time slots: each activity occupies its time range
  const buildSlotActivity = (dayPlan, slotHour) => {
    const activities = dayPlan.activities || [];
    for (const a of activities) {
      const startH = parseInt(String(a.start_time).split(':')[0], 10);
      const endH = parseInt(String(a.end_time).split(':')[0], 10);
      const endM = parseInt(String(a.end_time).split(':')[1] || '0', 10);
      const effectiveEnd = endM > 0 ? endH + 0.5 : endH;

      if (slotHour >= startH && slotHour < effectiveEnd) {
        return a;
      }
    }
    return null;
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="text-lg font-semibold flex items-center gap-2">
          <Clock className="w-5 h-5 text-warm-400" />
          课表视图
        </h3>
        <span className="text-xs text-ink-400">横向滚动查看</span>
      </div>

      <div className="overflow-x-auto">
        <div className="min-w-[700px]">
          {/* Header — day labels */}
          <div className="grid gap-1 mb-1" style={{ gridTemplateColumns: `70px repeat(${dayPlans.length}, 1fr)` }}>
            <div className="text-xs font-medium text-ink-400 uppercase py-2">时间</div>
            {dayPlans.map((dp, i) => (
              <div key={i} className="text-center py-2">
                <div className="font-semibold text-sm">D{dp.day_number}</div>
                <div className="text-xs text-ink-400">{fmt.formatDate(dp.date)}</div>
              </div>
            ))}
          </div>

          {/* Time slot rows */}
          {timeSlots.map((slot, rowIdx) => {
            const dayActivities = dayPlans.map((dp) => buildSlotActivity(dp, parseInt(slot)));
            const hasAny = dayActivities.some(Boolean);

            return (
              <motion.div
                key={slot}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: rowIdx * 0.015 }}
                className="grid gap-1 mb-0.5 min-h-[44px]"
                style={{ gridTemplateColumns: `70px repeat(${dayPlans.length}, 1fr)` }}
              >
                <div className="text-xs text-ink-400 py-1.5 text-right pr-2 font-mono">
                  {slot}
                </div>
                {dayActivities.map((act, dayIdx) => {
                  const isFirstRow = act && parseInt(String(act.start_time).split(':')[0], 10) === parseInt(slot);
                  if (!act || !isFirstRow) {
                    const hasActivityInSlot = !!act;
                    return (
                      <div key={dayIdx} className={`rounded-lg min-h-[36px]
                        ${hasActivityInSlot ? 'bg-warm-400/5 border border-dashed border-warm-400/20' :
                          hasAny ? 'bg-cream-50/50' : 'border border-transparent'}`} />
                    );
                  }

                  const startM = String(act.start_time).split(':')[1] || '00';
                  const endM = String(act.end_time).split(':')[1] || '00';
                  const timeLabel = `${String(act.start_time).substring(0, 5)}-${String(act.end_time).substring(0, 5)}`;

                  return (
                    <div key={dayIdx}
                      className="rounded-lg p-1.5 text-xs bg-warm-400/10 border border-warm-400/30 text-ink-700"
                      style={{ gridRow: 'span 1' }}
                    >
                      <div className="font-medium truncate">{fmt.activityTypeIcon(act.activity_type)} {act.title}</div>
                      <div className="text-ink-400 text-[10px] mt-0.5">{timeLabel}</div>
                    </div>
                  );
                })}
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
