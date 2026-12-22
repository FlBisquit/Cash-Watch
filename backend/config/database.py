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
    if "users" not in inspector.get_table_names():
        return

    columns = {column["name"] for column in inspector.get_columns("users")}
    if "birth_date" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE users ADD COLUMN birth_date DATE"))

    if "is_admin" not in columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT 0"))

    table_names = inspector.get_table_names()
    if "comments" in table_names:
        comment_columns = {column["name"] for column in inspector.get_columns("comments")}
        if "parent_id" not in comment_columns:
            with engine.begin() as connection:
                connection.execute(text("ALTER TABLE comments ADD COLUMN parent_id INTEGER"))


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()