import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ThumbsUp, ThumbsDown, AlertTriangle, RefreshCw, ArrowLeft, Send } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import { Link } from 'react-router-dom';
import * as api from '../services/api';

const feedbackOptions = [
  { value: 'LIKE', label: '👍 喜欢', icon: ThumbsUp, desc: '这个安排我很满意' },
  { value: 'DISLIKE', label: '👎 不喜欢', icon: ThumbsDown, desc: '这个景点/活动不太合适' },
  { value: 'CROWDED', label: '🧑‍🤝‍🧑 太拥挤', icon: AlertTriangle, desc: '人太多，想去人少的地方' },
  { value: 'ADJUST', label: '🔄 调整时间', icon: RefreshCw, desc: '时间安排需要调整' },
];

export default function FeedbackPage() {
  const { tripId } = useParams();
  const navigate = useNavigate();
  const [selectedType, setSelectedType] = useState(null);
  const [comment, setComment] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    if (!selectedType) return;
    setLoading(true);
    try {
      await api.adjustPlan(tripId, {
        feedback_type: selectedType,
        comment,
      });
      navigate(`/plan/generating/${tripId}`);
    } catch (err) {
      console.error('Failed to adjust:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-8 py-8">
      <div className="flex items-center gap-4">
        <Link to={`/plan/result/${tripId}`}>
          <Button variant="ghost" icon={ArrowLeft}>返回规划</Button>
        </Link>
      </div>

      <div>
        <h2 className="text-2xl font-semibold mb-2">行程反馈 & 调整</h2>
        <p className="text-ink-500">告诉 AI 你不满意的地方，它会为你重新优化行程</p>
      </div>

      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
        <Card className="space-y-6">
          <div>
            <h3 className="font-medium mb-4">你想反馈什么？</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {feedbackOptions.map((opt) => (
                <button
                  key={opt.value}
                  onClick={() => setSelectedType(opt.value)}
                  className={`p-4 rounded-card border-2 text-left transition-all
                    ${selectedType === opt.value
                      ? 'border-warm-400 bg-warm-400/5'
                      : 'border-border-light hover:border-cream-300'
                    }`}
                >
                  <div className="flex items-center gap-3">
                    <opt.icon className={`w-8 h-8 ${selectedType === opt.value ? 'text-warm-400' : 'text-ink-400'}`} />
                    <div>
                      <span className="font-medium text-ink-900">{opt.label}</span>
                      <p className="text-sm text-ink-500">{opt.desc}</p>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>

          <Input
            label="详细反馈（选填）"
            placeholder="告诉我们具体哪里不满意，AI 会更好地调整..."
            value={comment}
            onChange={(e) => setComment(e.target.value)}
            multiline
          />

          <div className="flex justify-end">
            <Button
              icon={Send}
              onClick={handleSubmit}
              disabled={!selectedType}
              loading={loading}
            >
              提交反馈并重新规划
            </Button>
          </div>
        </Card>
      </motion.div>
    </div>
  );
}
