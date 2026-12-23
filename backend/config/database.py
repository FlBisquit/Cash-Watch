import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./database.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


class Base(DeclarativeBase):
    pass


def ensure_schema():
    """Добавляет недостающие колонки в уже существующую базу без Alembic."""
    inspector = inspect(engine)
    table_names = inspector.get_table_names()
    if "users" not in table_names:
        return

    columns = {column["name"] for column in inspector.get_columns("users")}
    if "birth_date" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE users ADD COLUMN birth_date DATE"))

    if "is_admin" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0"))

    if "comments" in table_names:
        comment_columns = {column["name"] for column in inspector.get_columns("comments")}
        if "parent_id" not in comment_columns:
            with engine.begin() as connection:
                connection.execute(text("ALTER TABLE comments ADD COLUMN parent_id INTEGER"))

    if "posts" in table_names:
        post_columns = {column["name"] for column in inspector.get_columns("posts")}
        if "views" not in post_columns:
            with engine.begin() as connection:
                connection.execute(text("ALTER TABLE posts ADD COLUMN views INTEGER NOT NULL DEFAULT 0"))


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
