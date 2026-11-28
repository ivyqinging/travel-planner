import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRight, ArrowLeft, Check } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import ProgressBar from '../components/ui/ProgressBar';
import Stepper from '../components/ui/Stepper';
import usePreferenceStore from '../stores/usePreferenceStore';
import * as api from '../services/api';

const steps = ['旅行风格', '节奏与美食', '活动偏好', '住宿类型'];

export default function QuizPage() {
  const navigate = useNavigate();
  const [questions, setQuestions] = useState([]);
  const [currentStep, setCurrentStep] = useState(0);
  const [loading, setLoading] = useState(false);
  const { answers, setAnswer, getAnswersArray, setPreferenceId } = usePreferenceStore();

  useEffect(() => {
    api.getPreferenceQuestions().then(setQuestions).catch(console.error);
  }, []);

  // Group questions: map first 4 categories to steps
  const categories = ['travel_style', 'pace', 'activity', 'accommodation'];
  const currentCategory = categories[currentStep];
  const isLast = currentStep === steps.length - 1;
  const currentQuestions = questions.filter((q) => q.category === currentCategory);

  const handleNext = () => {
    if (isLast) {
      handleSubmit();
    } else {
      setCurrentStep((s) => s + 1);
    }
  };

  const handleSubmit = async () => {
    setLoading(true);
    try {
      // Use getState() to ensure we read latest answers
      const allAnswers = usePreferenceStore.getState().getAnswersArray();
      const result = await api.submitPreferences(allAnswers);
      setPreferenceId(result.id);
      navigate('/plan/new');
    } catch (err) {
      console.error('Submit error:', err);
      alert('提交失败，请检查网络连接后重试。\n\n如果持续失败，请确认后端服务是否已启动 (http://localhost:8000)');
    } finally {
      setLoading(false);
    }
  };

  // canProceed: for multi-select, need at least 1 item in array
  const canProceed = currentQuestions.some((q) => {
    const val = answers[q.id];
    if (q.multi) return Array.isArray(val) && val.length > 0;
    return !!val;
  });

  // Multi-select handler using getState() for latest state
  const handleMultiClick = (q, opt) => {
    const current = usePreferenceStore.getState().answers[q.id];
    const arr = Array.isArray(current) ? [...current] : [];
    const updated = arr.includes(opt.value)
      ? arr.filter((v) => v !== opt.value)
      : [...arr, opt.value];
    setAnswer(q.id, updated);
  };

  return (
    <div className="max-w-2xl mx-auto space-y-8 py-8">
      {/* Progress */}
      <div className="space-y-4">
        <Stepper steps={steps} current={currentStep} />
        <ProgressBar value={currentStep + 1} max={steps.length} showPercent />
      </div>

      {/* Question Card */}
      <AnimatePresence mode="wait">
        <motion.div
          key={currentStep}
          initial={{ opacity: 0, x: 40 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -40 }}
          transition={{ duration: 0.25 }}
        >
          {currentQuestions.map((q) => (
            <div key={q.id} className="mb-8">
              <h2 className="text-xl font-semibold mb-6">{q.question}</h2>
              <div className="grid gap-3">
                {q.options.map((opt) => {
                  const selected = q.multi
                    ? (Array.isArray(answers[q.id]) && answers[q.id]?.includes(opt.value))
                    : answers[q.id] === opt.value;

                  return (
                    <motion.button
                      key={opt.value}
                      type="button"
                      whileTap={{ scale: 0.98 }}
                      onClick={(e) => {
                        e.preventDefault();
                        if (q.multi) {
                          handleMultiClick(q, opt);
                        } else {
                          setAnswer(q.id, opt.value);
                        }
                      }}
                      className={`p-4 rounded-card border-2 text-left transition-all
                        ${selected
                          ? 'border-warm-400 bg-warm-400/5 shadow-sm'
                          : 'border-border-light hover:border-cream-300 hover:bg-cream-50'
                        }`}
                    >
                      <div className="flex items-center gap-3">
                        <span className="text-2xl">{opt.label.split(' ')[0]}</span>
                        <div>
                          <span className="font-medium text-ink-900">
                            {opt.label.replace(/^[^\s]+\s/, '')}
                          </span>
                          <p className="text-sm text-ink-500 mt-0.5">{opt.description}</p>
                        </div>
                        {selected && (
                          <Check className="w-5 h-5 text-warm-400 ml-auto shrink-0" />
                        )}
                      </div>
                    </motion.button>
                  );
                })}
              </div>
            </div>
          ))}
        </motion.div>
      </AnimatePresence>

      {/* Navigation */}
      <div className="flex justify-between pt-4 border-t border-border-light">
        <Button
          variant="ghost"
          icon={ArrowLeft}
          onClick={() => setCurrentStep((s) => Math.max(0, s - 1))}
          disabled={currentStep === 0}
        >
          上一步
        </Button>
        <Button
          icon={isLast ? Check : ArrowRight}
          onClick={handleNext}
          disabled={!canProceed}
          loading={loading}
        >
          {isLast ? '完成测试' : '下一步'}
        </Button>
      </div>
    </div>
  );
}
