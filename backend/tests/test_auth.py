from datetime import datetime, timezone

import jwt

from backend.config.settings import SECRET_KEY, TOKEN_EXPIRE_MINUTES

PASSWORD = "password123"


def login_form(client, email, password):
    return client.post("/login", data={"username": email, "password": password})


def test_register_and_login(client, make_user):
    make_user("anna")
    response = login_form(client, "anna@test.ru", PASSWORD)
    assert response.status_code == 200
    assert response.json()["access_token"]


def test_wrong_password(client, make_user):
    make_user("anna")
    response = login_form(client, "anna@test.ru", "00000000")
    assert response.status_code == 401


def test_duplicate_user(client, make_user):
    make_user("anna")
    data = {"username": "anna", "email": "other@test.ru", "password": PASSWORD}
    assert client.post("/register", json=data).status_code == 400


def test_token_required(client):
    assert client.get("/posts").status_code == 401
    assert client.get("/purchases").status_code == 401


def test_email_and_username_unique_ignore_case(client, make_user):
    make_user("anna")
    same_email = {"username": "other", "email": "ANNA@TEST.RU", "password": PASSWORD}
    same_name = {"username": "ANNA", "email": "other@test.ru", "password": PASSWORD}
    assert client.post("/register", json=same_email).status_code == 400
    assert client.post("/register", json=same_name).status_code == 400
    response = login_form(client, "AnNa@Test.Ru", PASSWORD)
    assert response.status_code == 200


def test_token_expires_in_one_hour(client, make_user):
    headers = make_user("anna")
    token = headers["Authorization"].split(" ", 1)[1]
    payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    remaining = payload["exp"] - datetime.now(timezone.utc).timestamp()
    assert abs(remaining - TOKEN_EXPIRE_MINUTES * 60) < 10


def test_missing_token_error_is_russian(client):
    response = client.get("/posts")
    assert response.status_code == 401
    assert "Требуется авторизация" in response.json()["detail"]


def test_validation_errors_are_russian(client, make_user):
    headers = make_user("anna")
    response = client.post("/posts", json={"title": "", "price": "abc"}, headers=headers)
    assert response.status_code == 422
    messages = "; ".join(item["msg"] for item in response.json()["detail"])
    assert "заголовок" in messages
    assert "цена" in messages


def test_login_requires_form_data(client, make_user):
    make_user("anna")
    response = client.post("/login", params={"email": "anna@test.ru", "password": PASSWORD})
    assert response.status_code == 422
    assert "username" in str(response.json()["detail"])


def test_long_password_does_not_crash(client, make_user):
    make_user("anna")
    long_password = "а" * 50  # 100 байт в UTF-8, больше лимита bcrypt 72 байта
    register = client.post(
        "/register",
        json={"username": "boris", "email": "boris@test.ru", "password": long_password},
    )
    assert register.status_code == 422
    assert "72 байт" in str(register.json()["detail"])

    login = login_form(client, "anna@test.ru", long_password)
    assert login.status_code == 401
    assert login.json()["detail"] == "Неверный email или пароль"


def test_registration_validates_email_and_password_length(client):
    bad_email = client.post(
        "/register",
        json={"username": "anna", "email": "notanemail", "password": PASSWORD},
    )
    assert bad_email.status_code == 422
    assert "электронной почты" in str(bad_email.json()["detail"])

    short_password = client.post(
        "/register",
        json={"username": "anna", "email": "anna@test.ru", "password": "1234567"},
    )
    assert short_password.status_code == 422
    assert "пароль" in str(short_password.json()["detail"])

    blank_username = client.post(
        "/register",
        json={"username": "  ", "email": "anna@test.ru", "password": PASSWORD},
    )
    assert blank_username.status_code == 400
    assert "Имя пользователя" in blank_username.json()["detail"]
