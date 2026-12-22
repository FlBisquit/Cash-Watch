export default function AuthForm({ isLogin, loading, error, onSubmit, onToggleMode }) {
  return (
    <section className="card auth-card">
      <h2>{isLogin ? "Вход" : "Регистрация"}</h2>
      <form key={isLogin ? "login" : "register"} onSubmit={onSubmit} className="stack-form">
        {!isLogin && (
          <input
            name="username"
            placeholder="Имя пользователя"
            maxLength={30}
            autoComplete="username"
            required
          />
        )}
        <input name="email" type="email" placeholder="Email" maxLength={255} autoComplete="email" required />
        <input
          name="password"
          type="password"
          placeholder="Пароль"
          autoComplete={isLogin ? "current-password" : "new-password"}
          minLength={isLogin ? undefined : 8}
          required
        />
        <button disabled={loading}>{isLogin ? "Войти" : "Зарегистрироваться"}</button>
      </form>
      {error && <p role="alert">{error}</p>}
      <button className="link-button" onClick={onToggleMode}>
        {isLogin ? "Нет аккаунта? Регистрация" : "Уже есть аккаунт? Войти"}
      </button>
    </section>
  );
}
