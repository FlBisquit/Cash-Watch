import { renderToStaticMarkup } from "react-dom/server";
import { expect, test } from "vitest";
import PostCard from "../src/components/PostCard.jsx";
import PurchaseList from "../src/components/PurchaseList.jsx";

const post = { id: 1, title: "Пост", content: "Секрет", is_paid: true, price: 100 };

test("закрытый пост показывает кнопку покупки", () => {
  const html = renderToStaticMarkup(<PostCard post={{ ...post, is_locked: true, content: "" }} />);
  expect(html).toContain("Купить за 100.00");
});

test("открытый пост показывает текст", () => {
  const html = renderToStaticMarkup(<PostCard post={{ ...post, is_locked: false }} />);
  expect(html).toContain("Секрет");
  expect(html).not.toContain("Купить за");
});

test("история показывает покупку", () => {
  const items = [
    { id: 1, post_title: "Пост", price: 100, purchased_at: "2026-01-01T10:00:00", buyer_username: "boris" },
  ];
  const html = renderToStaticMarkup(
    <PurchaseList title="Мои продажи" items={items} userKey="buyer_username" userLabel="Покупатель" />,
  );
  expect(html).toContain("boris");
});
