import { useEffect, useState } from "react";
import { X } from "lucide-react";
import { getPurchases } from "../api.js";
import { useAuth } from "../store/useAuth.js";
import PurchaseList from "./PurchaseList.jsx";

export default function PurchasesModal({ onClose }) {
  const { token, logout } = useAuth();
  const [history, setHistory] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;
    getPurchases(token)
      .then((data) => {
        if (!cancelled) setHistory(data);
      })
      .catch((err) => {
        if (cancelled) return;
        if (err.status === 401) logout();
        else setError(err.message);
      });
    return () => {
      cancelled = true;
    };
  }, [token, logout]);

  useEffect(() => {
    function handleKey(event) {
      if (event.key === "Escape") onClose();
    }
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [onClose]);

  return (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <section className="modal" role="dialog" aria-modal="true" aria-label="История покупок">
        <div className="modal-header">
          <h2>История</h2>
          <button
            type="button"
            className="secondary modal-close"
            onClick={onClose}
            aria-label="Закрыть историю"
          >
            <X size={20} />
          </button>
        </div>
        {error && <p role="alert">{error}</p>}
        {!history && !error && <p className="muted">Загрузка...</p>}
        {history && (
          <>
            <PurchaseList
              title="Мои покупки"
              items={history.bought}
              userKey="seller_username"
              userLabel="Продавец"
            />
            <PurchaseList
              title="Мои продажи"
              items={history.sold}
              userKey="buyer_username"
              userLabel="Покупатель"
            />
          </>
        )}
      </section>
    </div>
  );
}
