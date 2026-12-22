import { Plus } from "lucide-react";

export default function MainLayout({
  isAuthenticated,
  onLogout,
  onOpenProfile,
  onCreatePost,
  onOpenPurchases,
  children,
}) {
  return (
    <main className="page">
      <header className="page-header">
        <div>
          <p className="eyebrow">Cash Watch</p>
          <h1>Лента постов</h1>
        </div>
        {isAuthenticated && (
          <div className="header-actions">
            <button
              type="button"
              className="secondary icon-button create-button"
              onClick={onCreatePost}
              aria-label="Создать пост"
              title="Создать пост"
            >
              <Plus size={20} strokeWidth={2.5} />
            </button>
            <button className="secondary" onClick={onOpenPurchases}>
              История
            </button>
            <button className="secondary" onClick={onOpenProfile}>
              Профиль
            </button>
            <button className="secondary logout" onClick={onLogout}>
              Выйти
            </button>
          </div>
        )}
      </header>
      {children}
    </main>
  );
}
