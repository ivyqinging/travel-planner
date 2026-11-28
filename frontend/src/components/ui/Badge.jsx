const colorMap = {
  warm: 'badge-warm',
  neutral: 'badge-neutral',
  green: 'bg-green-50 text-green-700',
  red: 'bg-red-50 text-red-600',
  blue: 'bg-blue-50 text-blue-700',
  yellow: 'bg-yellow-50 text-yellow-700',
};

export default function Badge({ children, color = 'neutral', className = '', icon: Icon = null }) {
  return (
    <span className={`badge ${colorMap[color] || colorMap.neutral} ${className}`}>
      {Icon && <Icon className="w-3.5 h-3.5 mr-1" />}
      {children}
    </span>
  );
}
