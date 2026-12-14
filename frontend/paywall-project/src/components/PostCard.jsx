import PostForm from "./PostForm.jsx";

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("ru-RU");
}

export default function PostCard({
  post,
  isEditing,
  editForm,
  setEditForm,
  saving,
  onStartEdit,
  onCancelEdit,
  onUpdate,
}) {
  return (
    <article className="card post-card">
      <div className="post-top">
        <div>
          <p className="post-author">{post.author_username || "Автор"}</p>
          <p className="muted post-date">{formatDate(post.created_at)}</p>
        </div>
        <div className="post-badges">
          <span className={`badge ${post.is_paid ? "badge-paid" : "badge-free"}`}>
            {post.is_paid ? `Платный · ${Number(post.price).toFixed(2)}` : "Бесплатный"}
          </span>
          {post.is_owner && <span className="badge badge-owner">Ваш пост</span>}
        </div>
      </div>

      {isEditing ? (
        <PostForm
          form={editForm}
          setForm={setEditForm}
          onSubmit={onUpdate}
          submitLabel="Сохранить"
          saving={saving}
          onCancel={onCancelEdit}
        />
      ) : (
        <>
          <h3 className="post-title">{post.title}</h3>
          {post.image && <img className="post-image" src={post.image} alt="" loading="lazy" />}
          <p className="post-content">{post.content}</p>
          {post.is_owner && (
            <div className="form-actions">
              <button className="secondary" onClick={() => onStartEdit(post)}>
                Редактировать
              </button>
            </div>
          )}
        </>
      )}
    </article>
  );
}
