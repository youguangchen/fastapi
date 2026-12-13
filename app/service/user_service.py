# 用户业务处理
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.schemas.user import UserSchema


def _to_schema(user: User) -> dict:
    return UserSchema.model_validate(user).model_dump(by_alias=True)

def select_user_by_user_name(db: Session, username: str) -> dict | None:
    user = db.execute(select(User).where(User.username == username)).scalar_one_or_none()
    if user is None:
        return None
    return _to_schema(user)
