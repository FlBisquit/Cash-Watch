def test_register_and_login(client, make_user):
    make_user("anna")
    response = client.post("/login", params={"email": "anna@test.ru", "password": "12345"})
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_wrong_password(client, make_user):
    make_user("anna")
    response = client.post("/login", params={"email": "anna@test.ru", "password": "000"})
    assert response.status_code == 401


def test_duplicate_user(client, make_user):
    make_user("anna")
    data = {"username": "anna", "email": "other@test.ru", "password": "12345"}
    assert client.post("/register", json=data).status_code == 400


def test_token_required(client):
    assert client.get("/posts").status_code == 401
    assert client.get("/purchases").status_code == 401
