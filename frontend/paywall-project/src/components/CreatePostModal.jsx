import { useEffect, useState } from "react";
import { X } from "lucide-react";
import { createPost } from "../api.js";
import { useAuth } from "../store/useAuth.js";
import PostForm from "./PostForm.jsx";

const emptyPost = {
  title: "",
  content: "",
  image: "",
  is_paid: false,
  price: "",
};

function postPayload(form) {
  const isPaid = Boolean(form.is_paid);
  const price = form.price === "" ? 0 : Number(form.price);
  return {
    title: form.title.trim(),
    content: form.content.trim(),
    image: form.image.trim() || null,
    is_paid: isPaid,
    price: isPaid ? price : 0,
  };
}

export default function CreatePostModal({ onClose, onCreated }) {
  const { token, logout } = useAuth();
  const [form, setForm] = useState(emptyPost);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    function handleKey(event) {
      if (event.key === "Escape") onClose();
    }
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [onClose]);

  async function handleSubmit(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    try {
      await createPost(postPayload(form), token);
      onCreated();
      onClose();
    } catch (err) {
      if (err.status === 401) {
        logout();
      } else {
        setError(err.message);
      }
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
      <section className="modal" role="dialog" aria-modal="true" aria-label="Новый пост">
        <div className="modal-header">
          <div>
            <h2>Новый пост</h2>
            <p className="muted">Поделитесь тем, что важно</p>
          </div>
          <button
            type="button"
            className="secondary modal-close"
            onClick={onClose}
            aria-label="Закрыть окно создания поста"
          >
            <X size={20} />
          </button>
        </div>
        {error && <p role="alert">{error}</p>}
        <PostForm
          form={form}
          setForm={setForm}
          onSubmit={handleSubmit}
          submitLabel="Опубликовать"
          saving={saving}
          token={token}
        />
      </section>
    </div>
  );
}
