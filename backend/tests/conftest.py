import os
import tempfile

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
os.environ.setdefault("SECRET_KEY", "test-secret-key-at-least-32-bytes-long")

import pytest
from fastapi.testclient import TestClient

from backend.config.database import Base, SessionLocal, engine
from backend.main import app
from backend.make_admin import set_admin


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    return TestClient(app)


@pytest.fixture
def make_user(client):
    def create(name, admin=False):
        email = f"{name}@test.ru"
        response = client.post(
            "/register", json={"username": name, "email": email, "password": "password123"}
        )
        if admin:
            with SessionLocal() as db:
                set_admin(db, email)
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return create


@pytest.fixture
def make_post(client):
    def create(headers, price=0):
        data = {
            "title": "Заголовок",
            "content": "Секретный текст",
            "image": "secret.png",
            "is_paid": price > 0,
            "price": price,
        }
        return client.post("/posts", json=data, headers=headers).json()

    return create
