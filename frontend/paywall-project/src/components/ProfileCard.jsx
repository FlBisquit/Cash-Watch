export default function ProfileCard({ profile, error }) {
  return (
    <section className="card profile-card">
      <h2>Профиль</h2>
      {profile ? (
        <div className="profile-meta">
          <span className="profile-name">{profile.username}</span>
          <span className="muted">{profile.email}</span>
        </div>
      ) : (
        !error && <p className="muted">Загрузка профиля...</p>
      )}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
