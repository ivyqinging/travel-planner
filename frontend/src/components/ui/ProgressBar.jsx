import { motion } from 'framer-motion';

export default function ProgressBar({ value = 0, max = 1, label, showPercent = false, className = '' }) {
  const percent = Math.min(100, Math.round((value / max) * 100));

  return (
    <div className={`space-y-1 ${className}`}>
      {(label || showPercent) && (
        <div className="flex justify-between text-sm">
          {label && <span className="text-ink-700">{label}</span>}
          {showPercent && <span className="text-ink-500">{percent}%</span>}
        </div>
      )}
      <div className="progress-track">
        <motion.div
          className="progress-fill"
          initial={{ width: 0 }}
          animate={{ width: `${percent}%` }}
          transition={{ duration: 0.5, ease: 'easeOut' }}
        />
      </div>
    </div>
  );
}
