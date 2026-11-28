import { Calendar, MapPin, Clock } from 'lucide-react';
import Card from '../ui/Card';
import Badge from '../ui/Badge';
import * as fmt from '../../utils/formatters';

export default function DayCard({ dayNumber, date, activities = [], weather, onClick }) {
  return (
    <Card hover onClick={onClick} className="space-y-3">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-full bg-cream-100 flex items-center justify-center font-bold text-warm-500">
            {dayNumber}
          </div>
          <div>
            <div className="font-medium">第 {dayNumber} 天</div>
            <div className="text-sm text-ink-400 flex items-center gap-1">
              <Calendar className="w-3 h-3" />
              {fmt.formatDate(date)}
            </div>
          </div>
        </div>
        {weather && (
          <Badge color="blue">{weather}</Badge>
        )}
      </div>

      {/* Activity preview */}
      {activities.length > 0 && (
        <div className="space-y-1.5">
          {activities.slice(0, 3).map((act, i) => (
            <div key={i} className="flex items-center gap-2 text-sm">
              <span>{fmt.activityTypeIcon(act.activity_type)}</span>
              <span className="text-ink-700">{act.title}</span>
              <span className="text-ink-400 text-xs ml-auto">
                {fmt.formatTime(act.start_time)}-{fmt.formatTime(act.end_time)}
              </span>
            </div>
          ))}
          {activities.length > 3 && (
            <p className="text-xs text-ink-400 pl-6">还有 {activities.length - 3} 个活动...</p>
          )}
        </div>
      )}
    </Card>
  );
}
