import { useState } from "react";
import "./App.css";
import MainLayout from "./layouts/MainLayout.jsx";
import HomePage from "./pages/HomePage.jsx";
import CreatePostModal from "./components/CreatePostModal.jsx";
import ProfileModal from "./components/ProfileModal.jsx";
import PurchasesModal from "./components/PurchasesModal.jsx";
import { AuthProvider } from "./store/AuthContext.jsx";
import { useAuth } from "./store/useAuth.js";

function AppContent() {
  const { token, logout } = useAuth();
  const [profileTarget, setProfileTarget] = useState(null);
  const [postModalOpen, setPostModalOpen] = useState(false);
  const [postsVersion, setPostsVersion] = useState(0);
  const [purchasesOpen, setPurchasesOpen] = useState(false);

  function handleFeedChanged() {
    setPostsVersion((value) => value + 1);
  }

  return (
    <MainLayout
      isAuthenticated={Boolean(token)}
      onLogout={logout}
      onOpenProfile={() => setProfileTarget("me")}
      onCreatePost={() => setPostModalOpen(true)}
      onOpenPurchases={() => setPurchasesOpen(true)}
    >
      <HomePage onOpenProfile={setProfileTarget} postsVersion={postsVersion} />
      {postModalOpen && (
        <CreatePostModal
          onClose={() => setPostModalOpen(false)}
          onCreated={handleFeedChanged}
        />
      )}
      {purchasesOpen && token && <PurchasesModal onClose={() => setPurchasesOpen(false)} />}
      {profileTarget !== null && (
        <ProfileModal
          key={profileTarget}
          targetUserId={profileTarget}
          onClose={() => setProfileTarget(null)}
          onUpdated={handleFeedChanged}
        />
      )}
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
