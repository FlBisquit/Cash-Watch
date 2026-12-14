export default function PostForm({ form, setForm, onSubmit, submitLabel, saving, onCancel }) {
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
        Ссылка на изображение (необязательно)
        <input
          value={form.image}
          onChange={(e) => setForm({ ...form, image: e.target.value })}
          placeholder="https://..."
        />
      </label>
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
        <button disabled={saving}>{saving ? "Сохранение..." : submitLabel}</button>
        {onCancel && (
          <button type="button" className="secondary" onClick={onCancel} disabled={saving}>
            Отмена
          </button>
        )}
      </div>
    </form>
  );
}
