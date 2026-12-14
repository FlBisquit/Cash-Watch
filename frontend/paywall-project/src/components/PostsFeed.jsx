import PostCard from "./PostCard.jsx";

export default function PostsFeed({
  posts,
  loading,
  error,
  onRefresh,
  editingId,
  editForm,
  setEditForm,
  saving,
  onStartEdit,
  onCancelEdit,
  onUpdate,
}) {
  return (
    <section className="feed">
      <div className="feed-header">
        <h2>Лента</h2>
        <button className="secondary" onClick={onRefresh} disabled={loading}>
          Обновить
        </button>
      </div>
      {error && <p role="alert">{error}</p>}
      {loading ? (
        <p className="muted">Загрузка постов...</p>
      ) : posts.length === 0 ? (
        <div className="card empty-state">
          <p>Постов пока нет.</p>
          <p className="muted">Создайте первый пост — он появится здесь.</p>
        </div>
      ) : (
        <div className="posts-list">
          {posts.map((post) => (
            <PostCard
              key={post.id}
              post={post}
              isEditing={editingId === post.id}
              editForm={editForm}
              setEditForm={setEditForm}
              saving={saving}
              onStartEdit={onStartEdit}
              onCancelEdit={onCancelEdit}
              onUpdate={onUpdate}
            />
          ))}
        </div>
      )}
    </section>
  );
}
