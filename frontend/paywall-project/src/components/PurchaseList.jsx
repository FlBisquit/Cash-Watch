export default function PurchaseList({ title, items, userKey, userLabel }) {
  return (
    <div className="profile-posts">
      <h3>{title}</h3>
      {items.length === 0 ? (
        <p className="muted">Пока пусто.</p>
      ) : (
        <div className="profile-post-list">
          {items.map((item) => (
            <article className="profile-post" key={item.id}>
              <h4>{item.post_title}</h4>
              <p className="muted post-date">
                {new Date(item.purchased_at).toLocaleString("ru-RU")}
              </p>
              <p className="muted profile-post-meta">
                {userLabel}: {item[userKey]} · {Number(item.price).toFixed(2)}
              </p>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
