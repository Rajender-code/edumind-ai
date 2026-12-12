
import {
  BrowserRouter,
  Routes,
  Route,
  Navigate
} from "react-router-dom";

// Authentication components
import Login from "./components/Login";
import ProtectedRoute from "./components/ProtectedRoute";

// Layout
import MainLayout from "./layouts/MainLayout";

// Dashboard
import Dashboard from "./components/dashboard/Dashboard";

// Pages
import Home from "./pages/Home";
import Courses from "./pages/Courses";
import CourseDetails from "./pages/CourseDetails";
import LessonDetails from "./pages/LessonDetails";
import Profile from "./pages/Profile";
import NotFound from "./pages/NotFound";
import AITutor from "./pages/AITutor";
import AIQuiz from "./pages/AIQuiz";
import KnowledgeChat from "./pages/KnowledgeChat";

function App() {
  return (
    <BrowserRouter>
      <Routes>

        {/* Public route */}
        <Route
          path="/login"
          element={<Login />}
        />

        {/* Protected application routes */}
        <Route
          element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }
        >

          {/* Default route */}
          <Route
            path="/"
            element={<Navigate to="/dashboard" replace />}
          />

          {/* Dashboard */}
          <Route
            path="/dashboard"
            element={<Dashboard />}
          />

          {/* Home */}
          <Route
            path="/home"
            element={<Home />}
          />

          {/* Courses */}
          <Route
            path="/courses"
            element={<Courses />}
          />

          {/* Individual course details */}
          <Route
            path="/courses/:slug"
            element={<CourseDetails />}
          />

          {/* Individual lesson details */}
          <Route
            path="/lessons/:slug"
            element={<LessonDetails />}
          />

          {/* User profile */}
          <Route
            path="/profile"
            element={<Profile />}
          />

          {/* AI Tutor */}
          <Route
            path="/ai-tutor"
            element={<AITutor />}
          />

          {/* AI-generated Practice Quiz */}
          <Route
            path="/ai-quiz"
            element={<AIQuiz />}
          />

          {/* RAG Knowledge Chat */}
          <Route
            path="/knowledge-chat"
            element={<KnowledgeChat />}
          />

        </Route>

        {/* Invalid routes */}
        <Route
          path="*"
          element={<NotFound />}
        />

      </Routes>
    </BrowserRouter>
  );
}

export default App;
