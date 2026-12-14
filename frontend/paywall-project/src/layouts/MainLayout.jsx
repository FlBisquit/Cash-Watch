export default function MainLayout({ isAuthenticated, onLogout, children }) {
  return (
    <main className="page">
      <header className="page-header">
        <div>
          <p className="eyebrow">Cash Watch</p>
          <h1>Лента постов</h1>
        </div>
        {isAuthenticated && (
          <button className="secondary logout" onClick={onLogout}>
            Выйти
          </button>
        )}
      </header>
      {children}
    </main>
  );
}
