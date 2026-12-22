def test_buy_opens_post_and_saves_history(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    post = make_post(anna, price=100)

    bought = client.post(f"/posts/{post['id']}/buy", headers=boris)
    assert bought.json()["content"] == "Секретный текст"
    assert client.get("/posts", headers=boris).json()[0]["is_locked"] is False

    buyer = client.get("/purchases", headers=boris).json()
    seller = client.get("/purchases", headers=anna).json()
    assert buyer["bought"][0]["seller_username"] == "anna"
    assert buyer["sold"] == []
    assert seller["sold"][0]["buyer_username"] == "boris"
    assert seller["sold"][0]["price"] == 100
    assert seller["bought"] == []


def test_history_keeps_old_price(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    post = make_post(anna, price=100)
    client.post(f"/posts/{post['id']}/buy", headers=boris)
    data = {"title": "Заголовок", "content": "Текст", "is_paid": True, "price": 500}
    client.put(f"/posts/{post['id']}", json=data, headers=anna)
    assert client.get("/purchases", headers=boris).json()["bought"][0]["price"] == 100


def test_sold_paid_post_cannot_become_free(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    post = make_post(anna, price=100)
    client.post(f"/posts/{post['id']}/buy", headers=boris)

    free_data = {"title": "Новый", "content": "Текст", "is_paid": False, "price": 0}
    response = client.put(f"/posts/{post['id']}", json=free_data, headers=anna)
    assert response.status_code == 400
    assert "бесплатным" in response.json()["detail"]

    cheaper_data = {"title": "Новый", "content": "Текст", "is_paid": True, "price": 50}
    assert client.put(f"/posts/{post['id']}", json=cheaper_data, headers=anna).status_code == 200


def test_cannot_buy_twice_own_or_free(client, make_user, make_post):
    anna, boris = make_user("anna"), make_user("boris")
    paid = make_post(anna, price=100)
    free = make_post(anna)
    client.post(f"/posts/{paid['id']}/buy", headers=boris)
    assert client.post(f"/posts/{paid['id']}/buy", headers=boris).status_code == 400
    assert client.post(f"/posts/{paid['id']}/buy", headers=anna).status_code == 400
    assert client.post(f"/posts/{free['id']}/buy", headers=boris).status_code == 400
    assert client.post("/posts/999/buy", headers=boris).status_code == 404
