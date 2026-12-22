def test_free_post_is_visible(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    make_post(anna)
    post = client.get("/posts", headers=boris).json()[0]
    assert post["content"] == "Секретный текст"
    assert post["is_locked"] is False


def test_paid_post_is_hidden(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    make_post(anna, price=100)
    post = client.get("/posts", headers=boris).json()[0]
    assert post["is_locked"] is True
    assert post["content"] == ""
    assert post["image"] is None


def test_author_and_admin_see_paid_post(client, make_user, make_post):
    anna, admin = make_user("anna"), make_user("admin", admin=True)
    make_post(anna, price=100)
    for headers in (anna, admin):
        post = client.get("/posts", headers=headers).json()[0]
        assert post["content"] == "Секретный текст"
        assert post["is_locked"] is False


def test_only_author_can_edit(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    post = make_post(anna)
    data = {"title": "Новый", "content": "Текст"}
    assert client.put(f"/posts/{post['id']}", json=data, headers=boris).status_code == 403
    assert client.put(f"/posts/{post['id']}", json=data, headers=anna).json()["title"] == "Новый"


def test_paid_post_needs_price(client, make_user):
    anna = make_user("anna")
    data = {"title": "a", "content": "b", "is_paid": True, "price": 0}
    assert client.post("/posts", json=data, headers=anna).status_code == 400
