import "./App.css";
import MainLayout from "./layouts/MainLayout.jsx";
import HomePage from "./pages/HomePage.jsx";
import { AuthProvider } from "./store/AuthContext.jsx";
import { useAuth } from "./store/useAuth.js";

function AppContent() {
  const { token, logout } = useAuth();

  return (
    <MainLayout isAuthenticated={Boolean(token)} onLogout={logout}>
      <HomePage />
    </MainLayout>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}
