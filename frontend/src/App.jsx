import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import { ClassLayout } from "./components/Layout";
import Admin from "./pages/Admin";
import Book from "./pages/Book";
import Classes from "./pages/Classes";
import Dashboard from "./pages/Dashboard";
import Login from "./pages/Login";
import Practice from "./pages/Practice";
import Signup from "./pages/Signup";
import Test from "./pages/Test";
import Textbook from "./pages/Textbook";
import Tutor from "./pages/Tutor";
import Visualize from "./pages/Visualize";

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <p className="p-10 text-navy">Opening MathGuide…</p>;
  }
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

function AdminOnly({ children }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <p className="p-10 text-navy">Opening MathGuide…</p>;
  }
  if (!user) return <Navigate to="/login" replace />;
  if (user.role !== "admin") return <Navigate to="/" replace />;
  return children;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />
      <Route
        path="/"
        element={
          <Protected>
            <Classes />
          </Protected>
        }
      />
      <Route
        path="/admin"
        element={
          <AdminOnly>
            <Admin />
          </AdminOnly>
        }
      />
      <Route
        path="/class/:classId"
        element={
          <Protected>
            <ClassLayout />
          </Protected>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="textbook/:chapterId?" element={<Textbook />} />
        <Route path="book" element={<Book />} />
        <Route path="visualize" element={<Visualize />} />
        <Route path="practice" element={<Practice />} />
        <Route path="test/:testId" element={<Test />} />
        <Route path="tutor" element={<Tutor />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
