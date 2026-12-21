"""Регрессионные тесты REST API сервиса user_backend.

Тесты адаптированы из лабораторной работы №4 (tests/test_user.py) под
проект backend: вместо фейковой БД используется SQLAlchemy-сессия над
SQLite в памяти, а роутер обращается к ней через подменённый класс Database.
"""

import os

# Настройки приложения читают переменные окружения при импорте модулей,
# поэтому для тестов, не требующих PostgreSQL, задаём значения по умолчанию.
os.environ.setdefault("DB_ADDR", "localhost")
os.environ.setdefault("DB_USER", "postgres")
os.environ.setdefault("DB_PASSWORD", "postgres")
os.environ.setdefault("DB_PORT", "5432")
os.environ.setdefault("DB_NAME", "test")

from importlib import import_module  # noqa: E402
from typing import Iterator  # noqa: E402

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from user_backend.__main__ import app  # noqa: E402
from user_backend.models.base import Base  # noqa: E402
from user_backend.models.user import User  # noqa: E402

user_router = import_module("user_backend.routers.user")

# Существующие в БД пользователи
USERS = [
    {"id": 1, "name": "Ivan Ivanov", "age": 25, "male": True},
    {"id": 2, "name": "Petr Petrov", "age": 32, "male": True},
]


class FakeDatabase:
    """Контекстный менеджер сессии, повторяющий интерфейс Database."""

    def __init__(self, maker: sessionmaker[Session]) -> None:
        self._maker = maker
        self._session: Session | None = None

    def __enter__(self) -> Session:
        self._session = self._maker()
        return self._session

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> bool:
        assert self._session is not None
        if exc_type is not None:
            self._session.rollback()
        else:
            self._session.commit()
        self._session.close()
        self._session = None
        return False


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """Поднимает SQLite-БД в памяти с исходными пользователями."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    maker = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    with maker() as session:
        session.add_all([User(**user) for user in USERS])
        session.commit()

    monkeypatch.setattr(
        user_router,
        "Database",
        lambda: FakeDatabase(maker),
    )

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(engine)
    engine.dispose()


def test_get_existed_user(client: TestClient) -> None:
    """Получение существующего пользователя."""
    response = client.get(f"/api/v1/users/{USERS[0]['id']}")
    assert response.status_code == 200
    assert response.json() == USERS[0]


def test_get_unexisted_user(client: TestClient) -> None:
    """Получение несуществующего пользователя."""
    response = client.get("/api/v1/users/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_get_all_users(client: TestClient) -> None:
    """Получение списка всех пользователей."""
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    assert response.json() == USERS


def test_create_user(client: TestClient) -> None:
    """Создание пользователя с корректными данными."""
    new_user = {"name": "Sergey Sergeev", "age": 30, "male": True}

    response = client.post("/api/v1/users/", json=new_user)
    assert response.status_code == 201
    assert response.json() == 3

    response = client.get("/api/v1/users/3")
    assert response.status_code == 200
    assert response.json() == {"id": 3, **new_user}


def test_update_user(client: TestClient) -> None:
    """Изменение данных пользователя."""
    changes = {"name": "Ivan Petrov", "age": 26}

    response = client.put(f"/api/v1/users/{USERS[0]['id']}", json=changes)
    assert response.status_code == 204
    assert response.content == b""

    response = client.get(f"/api/v1/users/{USERS[0]['id']}")
    assert response.status_code == 200
    assert response.json() == {**USERS[0], **changes}


def test_update_unexisted_user(client: TestClient) -> None:
    """Изменение несуществующего пользователя."""
    response = client.put("/api/v1/users/999", json={"name": "Nobody"})
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_user(client: TestClient) -> None:
    """Удаление пользователя."""
    response = client.delete("/api/v1/users", params={"user_id": USERS[1]["id"]})
    assert response.status_code == 204
    assert response.content == b""

    response = client.get(f"/api/v1/users/{USERS[1]['id']}")
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_unexisted_user(client: TestClient) -> None:
    """Удаление несуществующего пользователя."""
    response = client.delete("/api/v1/users", params={"user_id": 999})
    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}
