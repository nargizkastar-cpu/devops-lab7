import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Required settings for importing the application; tests use SQLite instead.
for key, value in {
    "DB_ADDR": "localhost",
    "DB_USER": "test",
    "DB_PASSWORD": "test",
    "DB_NAME": "test",
}.items():
    os.environ.setdefault(key, value)

from user_backend.__main__ import app
from user_backend.models.base import Base
from user_backend.models.user import User
import importlib
user_routes = importlib.import_module("user_backend.routers.user")


@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(engine)
    maker = sessionmaker(bind=engine, autoflush=False)

    class TestDatabase:
        def __enter__(self):
            self.session = maker()
            return self.session

        def __exit__(self, exc_type, exc_val, exc_tb):
            try:
                if exc_type is None:
                    self.session.commit()
                else:
                    self.session.rollback()
            finally:
                self.session.close()

    monkeypatch.setattr(user_routes, "Database", TestDatabase)
    with maker.begin() as session:
        session.add(User(id=1, name="Ivan Ivanov", age=20, male=True))
    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()


BASE = "/api/v1/users"


def test_get_existing_user(client):
    response = client.get(f"{BASE}/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1, "name": "Ivan Ivanov", "age": 20, "male": True
    }


def test_get_missing_user(client):
    response = client.get(f"{BASE}/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"


def test_create_user(client):
    response = client.post(f"{BASE}/", json={
        "name": "Anna", "age": 24, "male": False
    })
    assert response.status_code == 201
    user_id = response.json()
    assert isinstance(user_id, int)
    assert client.get(f"{BASE}/{user_id}").json()["name"] == "Anna"


def test_create_user_invalid_data(client):
    response = client.post(f"{BASE}/", json={
        "name": "Anna", "age": "not-a-number"
    })
    assert response.status_code == 422


def test_update_user_name(client):
    response = client.put(f"{BASE}/1", json={"name": "New name"})
    assert response.status_code == 204
    assert client.get(f"{BASE}/1").json()["name"] == "New name"


def test_delete_user(client):
    response = client.delete(BASE, params={"user_id": 1})
    assert response.status_code == 204
    assert client.get(f"{BASE}/1").status_code == 404


def test_get_users(client):
    response = client.get(f"{BASE}/")
    assert response.status_code == 200
    assert response.json()[0]["id"] == 1
def test_demo(): assert False
