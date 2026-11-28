import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Users, Calendar, Wallet, MapPin } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';
import Input from '../components/ui/Input';
import Select from '../components/ui/Select';
import useTripStore from '../stores/useTripStore';
import usePreferenceStore from '../stores/usePreferenceStore';
import { TRANSPORT_PREFERENCES, POPULAR_CITIES } from '../utils/constants';
import * as api from '../services/api';

const cityOptions = POPULAR_CITIES.map((c) => ({ value: c, label: c }));

export default function PlanInputPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [errors, setErrors] = useState({});
  const { tripForm, setTripForm, setCurrentTripId } = useTripStore();
  const { preferenceId } = usePreferenceStore();

  const update = (field, value) => {
    setTripForm({ [field]: value });
    // Clear error when user types
    if (errors[field]) {
      setErrors((e) => ({ ...e, [field]: null }));
    }
  };

  // Auto-calculate days when dates change
  const updateDates = (field, value) => {
    const updates = { [field]: value };
    const start = field === 'start_date' ? value : tripForm.start_date;
    const end = field === 'end_date' ? value : tripForm.end_date;
    if (start && end) {
      const days = Math.max(1, Math.ceil((new Date(end) - new Date(start)) / (1000 * 60 * 60 * 24)) + 1);
      updates.total_days = days;
    }
    setTripForm(updates);
  };

  const validate = () => {
    const errs = {};
    if (!tripForm.destination) errs.destination = '请输入目的地';
    if (!tripForm.departure_city) errs.departure_city = '请输入出发城市';
    if (!tripForm.start_date) errs.start_date = '请选择出发日期';
    if (!tripForm.end_date) errs.end_date = '请选择返回日期';
    if (!tripForm.total_budget || tripForm.total_budget <= 0) errs.total_budget = '请输入有效预算';
    setErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleSubmit = async () => {
    if (!validate()) return;
    setLoading(true);
    try {
      const trip = await api.createTrip({
        preference_id: preferenceId,
        ...tripForm,
      });
      setCurrentTripId(trip.id);
      navigate(`/plan/generating/${trip.id}`);
    } catch (err) {
      console.error('Failed to create trip:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-8 py-8">
      <div>
        <h2 className="text-2xl font-semibold mb-2">规划你的旅行</h2>
        <p className="text-ink-500">填写以下信息，AI 将为你生成个性化行程</p>
      </div>

      <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}>
        <Card className="space-y-6">
          {/* Destination & Departure */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="🏙️ 目的地"
              placeholder="你想去哪里？"
              value={tripForm.destination}
              onChange={(e) => update('destination', e.target.value)}
              error={errors.destination}
              list="cities-dest"
            />
            <datalist id="cities-dest">
              {POPULAR_CITIES.map((c) => <option key={c} value={c} />)}
            </datalist>
            <Input
              label="🏠 出发城市"
              placeholder="从哪个城市出发？"
              value={tripForm.departure_city}
              onChange={(e) => update('departure_city', e.target.value)}
              error={errors.departure_city}
              list="cities-dep"
            />
            <datalist id="cities-dep">
              {POPULAR_CITIES.map((c) => <option key={c} value={c} />)}
            </datalist>
          </div>

          {/* Dates */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="📅 出发日期"
              type="date"
              value={tripForm.start_date}
              onChange={(e) => updateDates('start_date', e.target.value)}
              error={errors.start_date}
            />
            <Input
              label="📅 返回日期"
              type="date"
              value={tripForm.end_date}
              onChange={(e) => updateDates('end_date', e.target.value)}
              error={errors.end_date}
            />
          </div>

          {/* People */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <Input
              label={`👥 旅行天数`}
              type="number"
              value={tripForm.total_days}
              onChange={(e) => update('total_days', parseInt(e.target.value) || 1)}
            />
            <Input
              label="🧑 成人"
              type="number"
              min={1}
              value={tripForm.num_adults}
              onChange={(e) => update('num_adults', parseInt(e.target.value) || 1)}
            />
            <Input
              label="👶 儿童"
              type="number"
              min={0}
              value={tripForm.num_children}
              onChange={(e) => update('num_children', parseInt(e.target.value) || 0)}
            />
          </div>

          {/* Budget & Transport */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Input
              label="💵 总预算 (元)"
              type="number"
              placeholder="例如：5000"
              value={tripForm.total_budget}
              onChange={(e) => update('total_budget', parseFloat(e.target.value) || 0)}
              error={errors.total_budget}
            />
            <Select
              label="🚗 交通偏好"
              options={TRANSPORT_PREFERENCES}
              value={tripForm.transport_preference}
              onChange={(e) => update('transport_preference', e.target.value)}
            />
          </div>

          {/* Special requirements */}
          <Input
            label="📝 特殊需求（选填）"
            placeholder="如：带宠物、素食、无障碍需求、亲子友好..."
            value={tripForm.special_requirements}
            onChange={(e) => update('special_requirements', e.target.value)}
          />

          {/* Submit */}
          <div className="flex justify-end pt-2">
            <Button icon={ArrowRight} onClick={handleSubmit} loading={loading}>
              生成智能规划
            </Button>
          </div>
        </Card>
      </motion.div>
    </div>
  );
}
