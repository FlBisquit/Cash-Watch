export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

function errorMessage(data, status) {
  const detail = data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail) && detail.length) {
    return detail.map((d) => d.msg).join("; ");
  }
  return `Ошибка запроса (${status})`;
}

async function request(path, { method = "GET", body, query, token } = {}) {
  const url = `/api${path}${query ? `?${new URLSearchParams(query)}` : ""}`;
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  if (token) headers.Authorization = `Bearer ${token}`;

  let res;
  try {
    res = await fetch(url, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError("Сервер не отвечает. Проверьте, что бекенд запущен.", 0);
  }

  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(errorMessage(data, res.status), res.status);
  return data;
}

function tokenFrom(data) {
  if (!data?.access_token) throw new ApiError("Сервер не вернул токен", 0);
  return data.access_token;
}

export const register = async ({ username, email, password }) =>
  tokenFrom(await request("/register", { method: "POST", body: { username, email, password } }));

export const login = async ({ email, password }) =>
  tokenFrom(await request("/login", { method: "POST", query: { email, password } }));

export const getProfile = (token) => request("/profile", { token });

export const getPosts = (token) => request("/posts", { token });

export const createPost = (payload, token) =>
  request("/posts", { method: "POST", body: payload, token });

export const updatePost = (postId, payload, token) =>
  request(`/posts/${postId}`, { method: "PUT", body: payload, token });
