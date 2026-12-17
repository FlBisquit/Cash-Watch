import { useState } from "react";
import { imageUrl, uploadImage } from "../api.js";

export default function PostForm({
  form,
  setForm,
  onSubmit,
  submitLabel,
  saving,
  onCancel,
  token,
}) {
  const [uploading, setUploading] = useState(false);
  const [imageError, setImageError] = useState("");

  async function handleFile(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setImageError("");
    try {
      const filename = await uploadImage(file, token);
      setForm({ ...form, image: filename });
    } catch (err) {
      setImageError(err.message);
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }

  return (
    <form className="post-form" onSubmit={onSubmit}>
      <label>
        Заголовок
        <input
          value={form.title}
          onChange={(e) => setForm({ ...form, title: e.target.value })}
          placeholder="Заголовок поста"
          maxLength={150}
          required
        />
      </label>
      <label>
        Текст
        <textarea
          value={form.content}
          onChange={(e) => setForm({ ...form, content: e.target.value })}
          placeholder="Что нового?"
          rows={5}
          required
        />
      </label>
      <label>
        Изображение поста (необязательно)
        <input
          type="file"
          accept="image/png,image/jpeg,image/gif,image/webp"
          onChange={handleFile}
          disabled={uploading || saving}
        />
      </label>
      {uploading && <p className="muted">Загрузка изображения...</p>}
      {imageError && <p role="alert">{imageError}</p>}
      {form.image && (
        <div className="image-preview">
          <img src={imageUrl(form.image)} alt="Предпросмотр изображения поста" />
          <button
            type="button"
            className="secondary"
            onClick={() => setForm({ ...form, image: "" })}
            disabled={uploading || saving}
          >
            Удалить фото
          </button>
        </div>
      )}
      <label className="checkbox-row">
        <input
          type="checkbox"
          checked={form.is_paid}
          onChange={(e) =>
            setForm({
              ...form,
              is_paid: e.target.checked,
              price: e.target.checked ? form.price : "",
            })
          }
        />
        Платный пост
      </label>
      {form.is_paid && (
        <label>
          Цена
          <input
            type="number"
            min="0"
            step="0.01"
            value={form.price}
            onChange={(e) => setForm({ ...form, price: e.target.value })}
            placeholder="Например, 199"
            required
          />
        </label>
      )}
      <div className="form-actions">
        <button disabled={saving || uploading}>
          {saving ? "Сохранение..." : submitLabel}
        </button>
        {onCancel && (
          <button
            type="button"
            className="secondary"
            onClick={onCancel}
            disabled={saving || uploading}
          >
            Отмена
          </button>
        )}
      </div>
    </form>
  );
}
