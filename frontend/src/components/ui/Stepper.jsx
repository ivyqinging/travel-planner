import { Check } from 'lucide-react';

export default function Stepper({ steps = [], current = 0, className = '' }) {
  return (
    <div className={`flex items-center justify-center gap-2 ${className}`}>
      {steps.map((step, index) => (
        <div key={index} className="flex items-center">
          <div className="flex flex-col items-center">
            <div
              className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium transition-colors
                ${index < current ? 'bg-warm-400 text-white' : index === current ? 'bg-warm-400 text-white' : 'bg-cream-200 text-ink-400'}`}
            >
              {index < current ? <Check className="w-4 h-4" /> : index + 1}
            </div>
            <span className={`text-xs mt-1 whitespace-nowrap ${index <= current ? 'text-ink-700' : 'text-ink-400'}`}>
              {step}
            </span>
          </div>
          {index < steps.length - 1 && (
            <div className={`w-8 md:w-16 h-0.5 mx-1 ${index < current ? 'bg-warm-400' : 'bg-cream-200'}`} />
          )}
        </div>
      ))}
    </div>
  );
}
