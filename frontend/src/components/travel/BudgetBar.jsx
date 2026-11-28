import { Wallet } from 'lucide-react';
import ProgressBar from '../ui/ProgressBar';
import * as fmt from '../../utils/formatters';

export default function BudgetBar({ spent = 0, total = 0, className = '' }) {
  const remaining = Math.max(0, total - spent);
  const percentSpent = total > 0 ? (spent / total) : 0;
  const isOverBudget = spent > total;

  return (
    <div className={`card-base p-5 space-y-3 ${className}`}>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Wallet className="w-5 h-5 text-warm-400" />
          <span className="font-medium">预算使用情况</span>
        </div>
        <div className="text-sm">
          <span className="text-ink-900 font-semibold">{fmt.formatCurrency(spent)}</span>
          <span className="text-ink-400"> / {fmt.formatCurrency(total)}</span>
        </div>
      </div>
      <ProgressBar
        value={spent}
        max={total}
        showPercent
      />
      <div className="flex justify-between text-sm">
        <span className={`font-medium ${isOverBudget ? 'text-red-500' : 'text-green-600'}`}>
          {isOverBudget
            ? `超预算 ${fmt.formatCurrency(spent - total)}`
            : `剩余 ${fmt.formatCurrency(remaining)}`}
        </span>
        <span className="text-ink-400">
          {percentSpent > 0.8 ? '⚠️ 预算紧张' : percentSpent > 0.5 ? '💡 合理支出' : '✅ 预算充裕'}
        </span>
      </div>
    </div>
  );
}
