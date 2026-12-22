import sys

from sqlalchemy import func

from backend.config.database import Base, SessionLocal, engine, ensure_schema
from backend.models import User


def set_admin(db, email: str, value: bool = True) -> bool:
    user = db.query(User).filter(func.lower(User.email) == email.strip().lower()).first()
    if not user:
        return False
    user.is_admin = value
    db.commit()
    return True


def main(args):
    if not args:
        print("Использование: python -m backend.make_admin email [--remove]")
        return 1
    ensure_schema()
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if not set_admin(db, args[0], "--remove" not in args):
            print("Пользователь не найден")
            return 1
    print("Готово")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
