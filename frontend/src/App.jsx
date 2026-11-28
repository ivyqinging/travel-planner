import { Routes, Route } from 'react-router-dom';
import Header from './components/layout/Header';
import Footer from './components/layout/Footer';
import PageContainer from './components/layout/PageContainer';

import HomePage from './pages/HomePage';
import QuizPage from './pages/QuizPage';
import PlanInputPage from './pages/PlanInputPage';
import PlanningPage from './pages/PlanningPage';
import ResultPage from './pages/ResultPage';
import DayDetailPage from './pages/DayDetailPage';
import FeedbackPage from './pages/FeedbackPage';
import HistoryPage from './pages/HistoryPage';

export default function App() {
  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <PageContainer>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/quiz" element={<QuizPage />} />
          <Route path="/plan/new" element={<PlanInputPage />} />
          <Route path="/plan/generating/:tripId" element={<PlanningPage />} />
          <Route path="/plan/result/:tripId" element={<ResultPage />} />
          <Route path="/plan/day/:tripId/:day" element={<DayDetailPage />} />
          <Route path="/plan/adjust/:tripId" element={<FeedbackPage />} />
          <Route path="/history" element={<HistoryPage />} />
        </Routes>
      </PageContainer>
      <Footer />
    </div>
  );
}
