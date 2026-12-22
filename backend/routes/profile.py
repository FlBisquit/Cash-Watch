from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.config.database import get_db
from backend.models import User
from backend.schemes.users_schema import UserProfileOut, UserUpdate
from backend.services.auth import get_user
from backend.services.profile import serialize_profile

router = APIRouter()


@router.get("/profile", response_model=UserProfileOut)
def profile(db: Session = Depends(get_db), user: User = Depends(get_user)):
    return serialize_profile(user, user, db)


@router.put("/profile", response_model=UserProfileOut)
def update_profile(
    profile_data: UserUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_user),
):
    provided = profile_data.model_fields_set

    if "username" in provided:
        username = (profile_data.username or "").strip()
        if not username:
            raise HTTPException(status_code=400, detail="Имя пользователя не может быть пустым")
        if db.query(User).filter(func.lower(User.username) == username.lower(), User.id != user.id).first():
            raise HTTPException(status_code=400, detail="Это имя пользователя уже занято")
        user.username = username

    if "description" in provided:
        user.description = (profile_data.description or "").strip() or None

    if "birth_date" in provided:
        if profile_data.birth_date is not None and profile_data.birth_date > date.today():
            raise HTTPException(status_code=400, detail="Дата рождения не может быть в будущем")
        user.birth_date = profile_data.birth_date

    if "avatar" in provided:
        user.avatar = (profile_data.avatar or "").strip() or None

    db.commit()
    db.refresh(user)
    return serialize_profile(user, user, db)


@router.get("/users/{user_id}/profile", response_model=UserProfileOut)
def user_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_user),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return serialize_profile(user, current_user, db)
