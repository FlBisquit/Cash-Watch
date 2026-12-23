import { memo } from "react";
import { RefreshCw } from "lucide-react";
import PostCard from "./PostCard.jsx";

function PostsFeed({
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
  onView,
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
              onView={onView}
            />
          ))}
        </div>
      )}
    </section>
  );
}

function areEqual(prev, next) {
  return (
    prev.posts === next.posts &&
    prev.loading === next.loading &&
    prev.error === next.error &&
    prev.editingId === next.editingId &&
    prev.editForm === next.editForm &&
    prev.saving === next.saving &&
    prev.token === next.token &&
    prev.onRefresh === next.onRefresh &&
    prev.onStartEdit === next.onStartEdit &&
    prev.onCancelEdit === next.onCancelEdit &&
    prev.onUpdate === next.onUpdate &&
    prev.onDelete === next.onDelete &&
    prev.onLike === next.onLike &&
    prev.onBuy === next.onBuy &&
    prev.onLoadComments === next.onLoadComments &&
    prev.onAddComment === next.onAddComment &&
    prev.onDeleteComment === next.onDeleteComment &&
    prev.onOpenProfile === next.onOpenProfile &&
    prev.onView === next.onView
  );
}

export default memo(PostsFeed, areEqual);
