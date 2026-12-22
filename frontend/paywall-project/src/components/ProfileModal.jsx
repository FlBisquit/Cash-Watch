import { useEffect, useState } from "react";
import { getProfile, getUserProfile, imageUrl, updateProfile, uploadImage } from "../api.js";
import { useAuth } from "../store/useAuth.js";

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleDateString("ru-RU");
}

function formatBirthDate(value) {
  if (!value) return "";
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleDateString("ru-RU");
}

export default function ProfileModal({ targetUserId, onClose, onUpdated }) {
  const { token, refreshProfile } = useAuth();
  const [profile, setProfile] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [avatarUploading, setAvatarUploading] = useState(false);
  const [avatarError, setAvatarError] = useState("");
  const [form, setForm] = useState({
    username: "",
    description: "",
    birth_date: "",
    avatar: "",
  });

  useEffect(() => {
    let cancelled = false;

    const request =
      targetUserId === "me" ? getProfile(token) : getUserProfile(targetUserId, token);

    request
      .then((data) => {
        if (cancelled) return;
        setProfile(data);
        setForm({
          username: data.username || "",
          description: data.description || "",
          birth_date: data.birth_date || "",
          avatar: data.avatar || "",
        });
      })
      .catch((err) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [targetUserId, token]);

  useEffect(() => {
    function handleKey(event) {
      if (event.key === "Escape") onClose();
    }
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [onClose]);

  async function handleAvatarFile(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    setAvatarUploading(true);
    setAvatarError("");
    try {
      const filename = await uploadImage(file, token);
      setForm((previous) => ({ ...previous, avatar: filename }));
    } catch (err) {
      setAvatarError(err.message);
    } finally {
      setAvatarUploading(false);
      event.target.value = "";
    }
  }

  async function handleSave(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      const payload = {
        username: form.username.trim(),
        description: form.description.trim() || null,
        birth_date: form.birth_date || null,
        avatar: form.avatar.trim() || null,
      };
      const data = await updateProfile(payload, token);
      setProfile(data);
      await refreshProfile();
      setEditing(false);
      onUpdated();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  return (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section className="modal" role="dialog" aria-modal="true" aria-label="Профиль">
        <div className="modal-header">
          <div className="profile-identity">
            {profile?.avatar ? (
              <img className="profile-avatar" src={imageUrl(profile.avatar)} alt="" />
            ) : (
              <div className="profile-avatar placeholder">
                {(profile?.username || "?").slice(0, 1).toUpperCase()}
              </div>
            )}
            <div>
              <h2>{profile?.username || "Профиль"}</h2>
              <p className="muted">
                {profile?.is_self ? "Ваш профиль" : "Профиль пользователя"}
              </p>
            </div>
          </div>
          <button
            type="button"
            className="secondary modal-close"
            onClick={onClose}
            aria-label="Закрыть профиль"
          >
            ×
          </button>
        </div>

        {error && <p role="alert">{error}</p>}
        {loading && <p className="muted">Загрузка профиля...</p>}

        {profile && (
          <>
            <div className="profile-stats">
              <div className="stat">
                <strong>{profile.posts_count}</strong>
                <span className="muted">Постов</span>
              </div>
              <div className="stat">
                <strong>{profile.comments_count}</strong>
                <span className="muted">Комментариев</span>
              </div>
              <div className="stat">
                <strong>{profile.likes_received}</strong>
                <span className="muted">Лайков</span>
              </div>
            </div>

            <div className="profile-details">
              {profile.is_self && (
                <p>
                  <span className="muted">Email: </span>
                  {profile.email}
                </p>
              )}
              <p>
                <span className="muted">Дата рождения: </span>
                {formatBirthDate(profile.birth_date) || "Не указана"}
              </p>
              <p>
                <span className="muted">На сайте с: </span>
                {formatDate(profile.created_at) || "—"}
              </p>
              {profile.description && <p className="profile-description">{profile.description}</p>}
            </div>

            {profile.is_self &&
              (editing ? (
                <form className="profile-edit-form" onSubmit={handleSave}>
                  <label>
                    Имя пользователя
                    <input
                      value={form.username}
                      onChange={(event) => setForm({ ...form, username: event.target.value })}
                      maxLength={30}
                      required
                    />
                  </label>
                  <label>
                    Описание
                    <textarea
                      value={form.description}
                      onChange={(event) => setForm({ ...form, description: event.target.value })}
                      placeholder="Расскажите о себе"
                      rows={3}
                      maxLength={1000}
                    />
                  </label>
                  <label>
                    Дата рождения (необязательно)
                    <input
                      type="date"
                      value={form.birth_date}
                      onChange={(event) => setForm({ ...form, birth_date: event.target.value })}
                    />
                  </label>
                  <label>
                    Аватар профиля (необязательно)
                    <input
                      type="file"
                      accept="image/png,image/jpeg,image/gif,image/webp"
                      onChange={handleAvatarFile}
                      disabled={avatarUploading || saving}
                    />
                  </label>
                  {avatarUploading && <p className="muted">Загрузка аватара...</p>}
                  {avatarError && <p role="alert">{avatarError}</p>}
                  {form.avatar && (
                    <div className="image-preview">
                      <img src={imageUrl(form.avatar)} alt="Предпросмотр аватара" />
                      <button
                        type="button"
                        className="secondary"
                        onClick={() => setForm((previous) => ({ ...previous, avatar: "" }))}
                        disabled={avatarUploading || saving}
                      >
                        Удалить фото
                      </button>
                    </div>
                  )}
                  <div className="form-actions">
                    <button disabled={saving || avatarUploading}>
                      {saving ? "Сохранение..." : "Сохранить"}
                    </button>
                    <button
                      type="button"
                      className="secondary"
                      onClick={() => setEditing(false)}
                      disabled={saving || avatarUploading}
                    >
                      Отмена
                    </button>
                  </div>
                </form>
              ) : (
                <button className="secondary" onClick={() => setEditing(true)}>
                  Редактировать профиль
                </button>
              ))}

            <div className="profile-posts">
              <h3>Посты</h3>
              {profile.posts.length === 0 ? (
                <p className="muted">Постов пока нет.</p>
              ) : (
                <div className="profile-post-list">
                  {profile.posts.map((post) => (
                    <article className="profile-post" key={post.id}>
                      <h4>{post.title}</h4>
                      <p className="muted post-date">{formatDate(post.created_at)}</p>
                      <p className="profile-post-excerpt">
                        {post.is_locked ? "Платный пост, содержимое скрыто" : post.content}
                      </p>
                      <p className="muted profile-post-meta">
                        ♥ {post.likes_count} · 💬 {post.comments_count}
                      </p>
                    </article>
                  ))}
                </div>
              )}
            </div>
          </>
        )}
      </section>
    </div>
  );
}
