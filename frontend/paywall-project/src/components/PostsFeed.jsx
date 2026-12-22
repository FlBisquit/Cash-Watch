import { RefreshCw } from "lucide-react";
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
  token,
  onStartEdit,
  onCancelEdit,
  onUpdate,
  onDelete,
  onLike,
  onBuy,
  onLoadComments,
  onAddComment,
  onDeleteComment,
  onOpenProfile,
}) {
  return (
    <section className="feed">
      <div className="feed-header">
        <h2>Лента</h2>
        <button
          type="button"
          className="secondary icon-button"
          onClick={onRefresh}
          disabled={loading}
          aria-label="Обновить ленту"
          title="Обновить ленту"
        >
          <RefreshCw size={18} className={loading ? "spin" : ""} />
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
              token={token}
              onStartEdit={onStartEdit}
              onCancelEdit={onCancelEdit}
              onUpdate={onUpdate}
              onDelete={onDelete}
              onLike={onLike}
              onBuy={onBuy}
              onLoadComments={onLoadComments}
              onAddComment={onAddComment}
              onDeleteComment={onDeleteComment}
              onOpenProfile={onOpenProfile}
            />
          ))}
        </div>
      )}
    </section>
  );
}
