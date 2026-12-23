import { memo, useState } from "react";
import { Eye, Heart, MessageCircle } from "lucide-react";
import CommentItem from "./CommentItem.jsx";
import PostForm from "./PostForm.jsx";
import { imageUrl } from "../api.js";

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("ru-RU");
}

function PostCard({
  post,
  isEditing,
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
  const [liking, setLiking] = useState(false);
  const [buying, setBuying] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [commentsOpen, setCommentsOpen] = useState(false);
  const [comments, setComments] = useState([]);
  const [commentsLoading, setCommentsLoading] = useState(false);
  const [commentText, setCommentText] = useState("");
  const [commentSaving, setCommentSaving] = useState(false);
  const [actionError, setActionError] = useState("");
  const [viewed, setViewed] = useState(false);

  async function refreshComments() {
    try {
      setComments(await onLoadComments(post.id));
    } catch (err) {
      setActionError(err.message);
    }
  }

  async function handleLike() {
    setLiking(true);
    setActionError("");
    try {
      await onLike(post.id);
    } catch (err) {
      setActionError(err.message);
    } finally {
      setLiking(false);
    }
  }

  async function handleBuy() {
    setBuying(true);
    setActionError("");
    try {
      await onBuy(post.id);
    } catch (err) {
      setActionError(err.message);
    } finally {
      setBuying(false);
    }
  }

  async function handleDelete() {
    if (!window.confirm("Удалить этот пост?")) return;
    setDeleting(true);
    setActionError("");
    try {
      await onDelete(post.id);
    } catch (err) {
      setActionError(err.message);
    } finally {
      setDeleting(false);
    }
  }

  async function toggleComments() {
    if (commentsOpen) {
      setCommentsOpen(false);
      return;
    }
    setCommentsOpen(true);
    setCommentsLoading(true);
    setActionError("");
    await refreshComments();
    setCommentsLoading(false);
  }

  async function handleSubmitComment(event) {
    event.preventDefault();
    const content = commentText.trim();
    if (!content) return;

    setCommentSaving(true);
    setActionError("");
    try {
      await onAddComment(post.id, content);
      setCommentText("");
      await refreshComments();
    } catch (err) {
      setActionError(err.message);
    } finally {
      setCommentSaving(false);
    }
  }

  async function handleReply(commentId, content) {
    setActionError("");
    try {
      await onAddComment(post.id, content, commentId);
      await refreshComments();
    } catch (err) {
      setActionError(err.message);
      throw err;
    }
  }

  async function handleDeleteComment(commentId) {
    setActionError("");
    try {
      await onDeleteComment(commentId, post.id);
      await refreshComments();
    } catch (err) {
      setActionError(err.message);
    }
  }

  function registerView() {
    if (viewed || post.is_locked) return;
    setViewed(true);
    void onView?.(post.id);
  }

  return (
    <article className="card post-card" onMouseEnter={registerView} onFocusCapture={registerView}>
      <div className="post-top">
        <div>
          <button className="author-button" onClick={() => onOpenProfile(post.author_id)}>
            {post.author_username || "Автор"}
          </button>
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
          token={token}
        />
      ) : (
        <>
          <h3 className="post-title">{post.title}</h3>
          {post.image && <img className="post-image" src={imageUrl(post.image)} alt="" loading="lazy" />}
          {post.is_locked ? (
            <div className="locked-post">
              <p className="muted">Содержимое доступно после покупки.</p>
              <button type="button" onClick={handleBuy} disabled={buying}>
                {buying ? "Покупка..." : `Купить за ${Number(post.price).toFixed(2)}`}
              </button>
            </div>
          ) : (
            <p className="post-content">{post.content}</p>
          )}

          {post.is_owner && (
            <div className="form-actions">
              <button className="secondary" onClick={() => onStartEdit(post)}>
                Редактировать
              </button>
              <button type="button" className="danger" onClick={handleDelete} disabled={deleting}>
                {deleting ? "Удаление..." : "Удалить"}
              </button>
            </div>
          )}

          <div className="post-actions">
            <button
              type="button"
              className={`action like ${post.liked_by_me ? "liked" : ""}`}
              onClick={handleLike}
              disabled={post.liked_by_me || liking}
              aria-label="Лайкнуть пост"
            >
              <Heart size={17} fill={post.liked_by_me ? "currentColor" : "none"} />
              <span>{post.likes_count}</span>
            </button>
            <button
              type="button"
              className={`action comment-toggle ${commentsOpen ? "active" : ""}`}
              onClick={toggleComments}
              aria-expanded={commentsOpen}
            >
              <MessageCircle size={17} />
              <span>{post.comments_count}</span>
            </button>
            <span className="action view-count" aria-label="Просмотры" title="Просмотры">
              <Eye size={17} />
              <span>{post.views ?? 0}</span>
            </span>
          </div>

          {actionError && <p role="alert">{actionError}</p>}

          {commentsOpen && (
            <div className="comments">
              {commentsLoading ? (
                <p className="muted">Загрузка комментариев...</p>
              ) : comments.length === 0 ? (
                <p className="muted">Комментариев пока нет.</p>
              ) : (
                <div className="comment-list">
                  {comments.map((comment) => (
                    <CommentItem
                      key={comment.id}
                      comment={comment}
                      rootId={comment.id}
                      postOwner={post.is_owner}
                      onReply={handleReply}
                      onDelete={handleDeleteComment}
                      onOpenProfile={onOpenProfile}
                    />
                  ))}
                </div>
              )}

              <form className="comment-composer" onSubmit={handleSubmitComment}>
                <textarea
                  value={commentText}
                  onChange={(event) => setCommentText(event.target.value)}
                  placeholder="Написать комментарий..."
                  rows={2}
                  maxLength={1000}
                />
                <div className="form-actions">
                  <button disabled={commentSaving || !commentText.trim()}>
                    {commentSaving ? "Отправка..." : "Отправить"}
                  </button>
                </div>
              </form>
            </div>
          )}
        </>
      )}
    </article>
  );
}

function arePostCardEqual(prev, next) {
  return (
    prev.post === next.post &&
    prev.isEditing === next.isEditing &&
    prev.editForm === next.editForm &&
    prev.saving === next.saving &&
    prev.token === next.token
  );
}

export default memo(PostCard, arePostCardEqual);
