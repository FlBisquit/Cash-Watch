import { useState } from "react";
import { CornerDownRight, Trash2 } from "lucide-react";
import { imageUrl } from "../api.js";

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("ru-RU");
}

export default function CommentItem({
  comment,
  rootId,
  postOwner,
  onReply,
  onDelete,
  onOpenProfile,
}) {
  const [replying, setReplying] = useState(false);
  const [replyText, setReplyText] = useState("");
  const [saving, setSaving] = useState(false);
  const canDelete = comment.is_owner || postOwner;

  function toggleReply() {
    if (replying) {
      setReplying(false);
      return;
    }
    setReplyText(`@${comment.author_username || "автор"} `);
    setReplying(true);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const content = replyText.trim();
    if (!content) return;

    setSaving(true);
    try {
      await onReply(rootId ?? comment.id, content);
      setReplyText("");
      setReplying(false);
    } catch {
      // Ошибка уже показана в карточке поста.
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="comment">
      {comment.author_avatar ? (
        <img className="comment-avatar" src={imageUrl(comment.author_avatar)} alt="" />
      ) : (
        <div className="comment-avatar placeholder">
          {(comment.author_username || "?").slice(0, 1).toUpperCase()}
        </div>
      )}
      <div className="comment-body">
        <div className="comment-head">
          <button className="author-button" onClick={() => onOpenProfile(comment.author_id)}>
            {comment.author_username || "Автор"}
          </button>
          <span className="muted post-date">{formatDate(comment.created_at)}</span>
          <button
            type="button"
            className="link-button comment-action"
            onClick={toggleReply}
          >
            <CornerDownRight size={14} /> Ответить
          </button>
          {canDelete && (
            <button
              type="button"
              className="link-button comment-action"
              onClick={() => onDelete(comment.id)}
            >
              <Trash2 size={14} /> Удалить
            </button>
          )}
        </div>
        <p className="comment-content">{comment.content}</p>

        {replying && (
          <form className="comment-composer reply-composer" onSubmit={handleSubmit}>
            <textarea
              value={replyText}
              onChange={(event) => setReplyText(event.target.value)}
              placeholder="Ваш ответ..."
              rows={2}
              maxLength={1000}
              autoFocus
            />
            <div className="form-actions">
              <button disabled={saving || !replyText.trim()}>
                {saving ? "Отправка..." : "Ответить"}
              </button>
              <button
                type="button"
                className="secondary"
                onClick={() => setReplying(false)}
                disabled={saving}
              >
                Отмена
              </button>
            </div>
          </form>
        )}

        {comment.replies?.length > 0 && (
          <div className="comment-replies">
            {comment.replies.map((reply) => (
              <CommentItem
                key={reply.id}
                comment={reply}
                rootId={rootId ?? comment.id}
                postOwner={postOwner}
                onReply={onReply}
                onDelete={onDelete}
                onOpenProfile={onOpenProfile}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
