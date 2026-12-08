import { useState } from "react";
import { register, login } from "./api.js";
import './App.css'

export default function App() {
  const [token, setToken] = useState(() => localStorage.getItem("token"));
  const [isLogin, setIsLogin] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget));
    setError("");
    setLoading(true);
    try {
      const newToken = await (isLogin ? login : register)(body);
      localStorage.setItem("token", newToken);
      setToken(newToken);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  if (token) {
    return (
      <main>
        <p>Вы вошли.</p>
        <button onClick={logout}>Выйти</button>
      </main>
    );
  }

  return (
    <main>
      <h1>{isLogin ? "Вход" : "Регистрация"}</h1>
      <form onSubmit={handleSubmit}>
        <p><input name="username" placeholder="Имя пользователя" maxLength={30} required /></p>
        {!isLogin && <p><input name="email" type="email" placeholder="Email" required /></p>}
        <p><input name="password" type="password" placeholder="Пароль" required /></p>
        <button disabled={loading}>{isLogin ? "Войти" : "Зарегистрироваться"}</button>
      </form>
      {error && <p role="alert">{error}</p>}
      <button onClick={() => { setIsLogin(!isLogin); setError(""); }}>
        {isLogin ? "Нет аккаунта? Регистрация" : "Уже есть аккаунт? Вход"}
      </button>
    </main>
  );
}
