from datetime import datetime, timedelta
from sqlmodel import Session, select
from app.models.user import User
from app.models.refresh_token import RefreshToken
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_token,
    hash_password,
    verify_password
)
from app.core.config import settings


def create_user(session: Session, email: str, password: str):
    user = User(
        email=email,
        password_hash=hash_password(password)
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


def authenticate_user(session: Session, email: str, password: str):
    stmt = select(User).where(User.email == email)
    user = session.exec(stmt).first() #exec(stmt) use

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user


def login_user(session: Session, user: User):
    access_token = create_access_token(user.id)

    refresh_token = create_refresh_token()
    hashed = hash_token(refresh_token)

    token = RefreshToken(
        user_id=user.id,
        token=hashed,
        expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )

    session.add(token)
    session.commit()

    return access_token, refresh_token


def refresh_user_token(session: Session, incoming_token: str):
    hashed = hash_token(incoming_token)

    stmt = select(RefreshToken).where(
        RefreshToken.token == hashed,
        RefreshToken.is_revoked == False
    )

    token = session.exec(stmt).first()

    if not token:
        return None

    if token.expires_at < datetime.utcnow():
        return None

    token.is_revoked = True

    new_refresh = create_refresh_token()
    new_hashed = hash_token(new_refresh)

    new_token = RefreshToken(
        user_id=token.user_id,
        token=new_hashed,
        expires_at=datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )

    session.add(new_token)
    session.commit()

    access_token = create_access_token(token.user_id)

    return access_token, new_refresh


def logout_user(session: Session, incoming_token: str):
    hashed = hash_token(incoming_token)

    stmt = select(RefreshToken).where(RefreshToken.token == hashed)
    token = session.exec(stmt).first()

    if token:
        token.is_revoked = True
        session.commit()