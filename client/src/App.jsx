import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext.jsx';
import Layout from './components/Layout.jsx';
import Login from './pages/Login.jsx';
import Register from './pages/Register.jsx';
import Dashboard from './pages/Dashboard.jsx';
import Upload from './pages/Upload.jsx';
import DocumentView from './pages/DocumentView.jsx';
import Quiz from './pages/Quiz.jsx';
import QuizStats from './pages/QuizStats.jsx';
import AttemptDetail from './pages/AttemptDetail.jsx';
import Landing from './pages/Landing.jsx';
import StudyPlanner from './pages/StudyPlanner.jsx';
import StudyPlanDetail from './pages/StudyPlanDetail.jsx';

function PrivateRoute({ children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

export default function App() {
  const { user } = useAuth();
  return (
    <Routes>
      <Route path="/" element={user ? <Navigate to="/dashboard" /> : <Landing />} />
      <Route path="/login" element={user ? <Navigate to="/dashboard" /> : <Login />} />
      <Route path="/register" element={user ? <Navigate to="/dashboard" /> : <Register />} />
      <Route
        element={
          <PrivateRoute>
            <Layout />
          </PrivateRoute>
        }
      >
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/upload" element={<Upload />} />
        <Route path="/documents/:id" element={<DocumentView />} />
        <Route path="/documents/:id/quiz" element={<Quiz />} />
        <Route path="/stats" element={<QuizStats />} />
        <Route path="/attempts/:id" element={<AttemptDetail />} />
        <Route path="/study-planner" element={<StudyPlanner />} />
        <Route path="/study-planner/:id" element={<StudyPlanDetail />} />
      </Route>
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}
