import { afterEach, expect, test, vi } from "vitest";
import { buyPost, getPurchases, imageUrl, login } from "../src/api.js";

function mockFetch(data, ok = true, status = 200) {
  const fetch = vi.fn().mockResolvedValue({ ok, status, json: async () => data });
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

afterEach(() => vi.unstubAllGlobals());

test("buyPost отправляет запрос с токеном", async () => {
  const fetch = mockFetch({ id: 1 });
  await buyPost(1, "abc");
  expect(fetch).toHaveBeenCalledWith("/api/posts/1/buy", {
    method: "POST",
    headers: { Authorization: "Bearer abc" },
    body: undefined,
  });
});

test("ошибка сервера показывается текстом", async () => {
  mockFetch({ detail: "Пост уже куплен" }, false, 400);
  await expect(buyPost(1, "abc")).rejects.toThrow("Пост уже куплен");
});

test("login отправляет email и пароль формой, а не в адресе", async () => {
  const fetch = mockFetch({ access_token: "abc" });
  await login({ email: "anna@test.ru", password: "password123" });
  const [url, options] = fetch.mock.calls[0];
  expect(url).toBe("/api/login");
  expect(options.method).toBe("POST");
  expect(options.headers["Content-Type"]).toBe("application/x-www-form-urlencoded");
  expect(options.body.toString()).toBe("username=anna%40test.ru&password=password123");
});

test("getPurchases возвращает историю", async () => {
  mockFetch({ bought: [], sold: [] });
  expect(await getPurchases("abc")).toEqual({ bought: [], sold: [] });
});

test("imageUrl добавляет путь к файлу", () => {
  expect(imageUrl("a.png")).toBe("/api/uploads/a.png");
  expect(imageUrl("")).toBe("");
});
