async function post(path, body) {
  const res = await fetch(`/api${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = data?.detail;
    throw new Error(typeof detail === "string" ? detail : `Ошибка сервера (${res.status})`);
  }
  if (!data?.access_token) throw new Error("Сервер не вернул токен");
  return data.access_token;
}

export const register = (body) => post("/register", body);
// /login на бэкенде пока заглушка; предполагается тело { username, password }
export const login = (body) => post("/login", body);
