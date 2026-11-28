import { Link } from 'react-router-dom';
import { motion } from 'framer-motion';
import { ArrowRight, Sparkles, MapPin, Calendar, Hotel, Utensils } from 'lucide-react';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';

const features = [
  { icon: Sparkles, title: 'AI 智能规划', desc: '根据你的偏好和预算，智能生成个性化旅行行程' },
  { icon: MapPin, title: '地图可视化', desc: '所有景点和住宿在地图上清晰标注，一目了然' },
  { icon: Calendar, title: '时间表管理', desc: '课表式每日时间表，行程紧凑又舒适' },
  { icon: Hotel, title: '住宿推荐', desc: '精选酒店和民宿推荐，价格透明可直接预订' },
];

const steps = [
  { step: 1, title: '完成偏好测试', desc: '告诉我们你的旅行喜好' },
  { step: 2, title: '输入行程参数', desc: '目的地、天数、预算' },
  { step: 3, title: 'AI 生成规划', desc: '智能体为你定制行程' },
  { step: 4, title: '出发！', desc: '查看详情，轻松出行' },
];

export default function HomePage() {
  return (
    <div className="space-y-16 py-8">
      {/* Hero */}
      <section className="text-center space-y-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="space-y-4"
        >
          <h1 className="text-4xl md:text-5xl font-bold">
            让每一段旅程
            <br />
            <span className="text-warm-500">都有 AI 相伴</span>
          </h1>
          <p className="text-ink-500 text-lg max-w-2xl mx-auto">
            回答几个简单问题，AI 智能体将为你规划完美的旅行行程 —
            包含景点、住宿、交通、美食和每日时间表。
          </p>
        </motion.div>
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.15 }}
          className="flex flex-col sm:flex-row gap-4 justify-center"
        >
          <Link to="/quiz">
            <Button size="lg" icon={ArrowRight}>
              开始规划旅程
            </Button>
          </Link>
          <Link to="/history">
            <Button variant="secondary" size="lg">
              查看历史记录
            </Button>
          </Link>
        </motion.div>
      </section>

      {/* Features */}
      <section>
        <h2 className="text-2xl font-semibold text-center mb-8">核心功能</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((f, i) => (
            <motion.div
              key={f.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 * i + 0.2 }}
            >
              <Card hover className="text-center">
                <f.icon className="w-10 h-10 text-warm-400 mx-auto mb-3" />
                <h3 className="font-semibold mb-2">{f.title}</h3>
                <p className="text-sm text-ink-500">{f.desc}</p>
              </Card>
            </motion.div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section>
        <h2 className="text-2xl font-semibold text-center mb-8">三步开始</h2>
        <div className="flex flex-col md:flex-row gap-6 justify-center">
          {steps.map((s, i) => (
            <motion.div
              key={s.step}
              initial={{ opacity: 0, x: -16 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.15 * i + 0.4 }}
              className="flex md:flex-col items-center gap-4 md:text-center"
            >
              <div className="w-12 h-12 rounded-full bg-warm-400 text-white flex items-center justify-center text-lg font-bold shrink-0">
                {s.step}
              </div>
              <div>
                <h4 className="font-semibold">{s.title}</h4>
                <p className="text-sm text-ink-500">{s.desc}</p>
              </div>
            </motion.div>
          ))}
        </div>
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
          className="text-center mt-8"
        >
          <Link to="/quiz">
            <Button size="lg" icon={ArrowRight}>
              开始我的旅行规划
            </Button>
          </Link>
        </motion.div>
      </section>
    </div>
  );
}
