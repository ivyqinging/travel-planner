import { Navigation, Clock, Car } from 'lucide-react';
import Card from '../ui/Card';
import Badge from '../ui/Badge';
import * as fmt from '../../utils/formatters';

export default function RouteCard({ from, to, distance, duration, mode = 'driving', className = '' }) {
  const modeLabels = {
    driving: { label: '驾车', icon: Car },
    walking: { label: '步行', icon: Navigation },
    transit: { label: '公共交通', icon: Navigation },
  };
  const modeInfo = modeLabels[mode] || modeLabels.driving;

  return (
    <Card className={`!p-4 ${className}`}>
      <div className="flex items-center gap-4">
        {/* From - To */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-warm-400 shrink-0" />
            <span className="font-medium text-sm truncate">{from}</span>
          </div>
          <div className="ml-1.5 h-6 w-0.5 bg-cream-200 my-0.5" />
          <div className="flex items-center gap-2">
            <div className="w-3 h-3 rounded-full bg-red-400 shrink-0" />
            <span className="text-sm truncate">{to}</span>
          </div>
        </div>

        {/* Stats */}
        <div className="flex items-center gap-3 shrink-0">
          <div className="text-center">
            <div className="text-lg font-semibold text-ink-900">
              {distance ? fmt.formatDuration(Math.round(distance / 1000)) : '--'}
            </div>
            <div className="text-xs text-ink-400">距离</div>
          </div>
          <div className="text-center">
            <div className="text-lg font-semibold text-ink-900">
              {duration ? fmt.formatDuration(Math.round(duration / 60)) : '--'}
            </div>
            <div className="text-xs text-ink-400">时间</div>
          </div>
          <Badge color="blue">{modeInfo.label}</Badge>
        </div>
      </div>
    </Card>
  );
}
