import { motion } from 'framer-motion';
import { MapPin } from 'lucide-react';
import Badge from '../ui/Badge';
import * as fmt from '../../utils/formatters';

/**
 * Vertical timeline view for a day's activities.
 * Shows activities in chronological order with connecting lines.
 */
export default function TimelineView({ activities = [], className = '' }) {
  if (activities.length === 0) {
    return (
      <div className="card-base p-8 text-center text-ink-400">
        <p>暂无活动安排</p>
      </div>
    );
  }

  return (
    <div className={`relative ${className}`}>
      {/* Vertical line */}
      <div className="absolute left-7 top-0 bottom-0 w-0.5 bg-cream-200" />

      {activities.map((act, idx) => (
        <motion.div
          key={act.id || idx}
          initial={{ opacity: 0, x: -12 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: idx * 0.08 }}
          className="relative pl-16 pb-5 last:pb-0"
        >
          {/* Time circle */}
          <div className="absolute left-2 top-1 w-10 h-10 rounded-full bg-white border-2 border-cream-200 flex items-center justify-center text-xs font-medium text-ink-600 z-10 shadow-sm">
            {fmt.formatTime(act.start_time)}
          </div>

          {/* Content card */}
          <div className="bg-cream-50 rounded-card p-4 border border-border-light hover:border-cream-300 transition-colors">
            <div className="flex items-start justify-between gap-3 mb-1">
              <div className="flex items-center gap-2">
                <span className="text-lg">{fmt.activityTypeIcon(act.activity_type)}</span>
                <span className="font-medium text-sm">{act.title}</span>
              </div>
              <Badge color="neutral" className="text-xs whitespace-nowrap">
                {fmt.formatTime(act.start_time)} - {fmt.formatTime(act.end_time)}
              </Badge>
            </div>
            {act.description && (
              <p className="text-xs text-ink-500 ml-7 mb-1">{act.description}</p>
            )}
            {act.location_name && (
              <div className="flex items-center gap-1 text-xs text-ink-400 ml-7">
                <MapPin className="w-3 h-3" />
                <span>{act.location_name}</span>
                {act.address && <span>· {act.address}</span>}
              </div>
            )}
          </div>
        </motion.div>
      ))}
    </div>
  );
}
