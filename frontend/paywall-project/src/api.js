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
  const isForm = body instanceof URLSearchParams;
  if (body) headers["Content-Type"] = isForm ? "application/x-www-form-urlencoded" : "application/json";
  if (token) headers.Authorization = `Bearer ${token}`;

  let res;
  try {
    res = await fetch(url, {
      method,
      headers,
      body: body ? (isForm ? body : JSON.stringify(body)) : undefined,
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
  tokenFrom(
    await request("/login", {
      method: "POST",
      body: new URLSearchParams({ username: email, password }),
    }),
  );

export const getProfile = (token) => request("/profile", { token });

export const getPosts = (token) => request("/posts", { token });

export const createPost = (payload, token) =>
  request("/posts", { method: "POST", body: payload, token });

export const updatePost = (postId, payload, token) =>
  request(`/posts/${postId}`, { method: "PUT", body: payload, token });

export const deletePost = (postId, token) =>
  request(`/posts/${postId}`, { method: "DELETE", token });

export const getComments = (postId, token) =>
  request(`/posts/${postId}/comments`, { token });

export const addComment = (postId, content, token, parentId = null) =>
  request(`/posts/${postId}/comments`, {
    method: "POST",
    body: { content, parent_id: parentId },
    token,
  });

export const deleteComment = (commentId, token) =>
  request(`/comments/${commentId}`, { method: "DELETE", token });

export const likePost = (postId, token) =>
  request(`/posts/${postId}/like`, { method: "POST", token });

export const viewPost = (postId, token) =>
  request(`/posts/${postId}/view`, { method: "POST", token });

export const buyPost = (postId, token) =>
  request(`/posts/${postId}/buy`, { method: "POST", token });

export const getPurchases = (token) => request("/purchases", { token });

export const getUserProfile = (userId, token) =>
  request(`/users/${userId}/profile`, { token });

export const updateProfile = (payload, token) =>
  request("/profile", { method: "PUT", body: payload, token });

export const uploadImage = async (file, token) => {
  const formData = new FormData();
  formData.append("file", file);

  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;

  let res;
  try {
    res = await fetch("/api/uploads/image", { method: "POST", headers, body: formData });
  } catch {
    throw new ApiError("Сервер не отвечает. Проверьте, что бекенд запущен.", 0);
  }

  const data = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(errorMessage(data, res.status), res.status);
  return data.filename;
};

export const imageUrl = (value) => {
  if (!value) return "";
  if (value.startsWith("http://") || value.startsWith("https://") || value.startsWith("/")) {
    return value;
  }
  return `/api/uploads/${value}`;
};
