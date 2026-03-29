from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from app.db.session import get_session
from app.schemas.auth import SignupRequest, LoginRequest, TokenResponse, RefreshRequest
from app.services.auth_service import (
    create_user,
    authenticate_user,
    login_user,
    refresh_user_token,
    logout_user
)
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/signup")
def signup(data: SignupRequest, session: Session = Depends(get_session)):
    existing = session.exec(
        select(User).where(User.email == data.email)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    user = create_user(session, data.email, data.password)
    access, refresh = login_user(session, user)

    return {
        "access_token": access,
        "refresh_token": refresh
    } #add user id in return 


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, session: Session = Depends(get_session)):
    user = authenticate_user(session, data.email, data.password)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access, refresh = login_user(session, user)

    return {
        "access_token": access,
        "refresh_token": refresh
    }


@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, session: Session = Depends(get_session)):
    result = refresh_user_token(session, data.refresh_token)

    if not result:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    access, refresh_token = result

    return {
        "access_token": access,
        "refresh_token": refresh_token
    }


@router.post("/logout")
def logout(data: RefreshRequest, session: Session = Depends(get_session)):
    logout_user(session, data.refresh_token)
    return {"message": "Logged out"} #add status code and error handling (in all, global catch)