from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.dependencies import Auth, DbSession
from app.core.security import create_access_token, verify_password
from app.models import FarmMembership, User, UserSession
from app.schemas.api import CurrentUserResponse, LoginRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == payload.email.lower(), User.is_active.is_(True)))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    query = select(FarmMembership).where(FarmMembership.user_id == user.id, FarmMembership.is_active.is_(True))
    if payload.farm_id:
        query = query.where(FarmMembership.farm_id == payload.farm_id)
    memberships = list(db.scalars(query).all())
    if not memberships:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No active farm membership")
    membership = memberships[0]

    session = UserSession(user_id=user.id, expires_at=datetime.now(UTC))
    db.add(session)
    db.flush()
    token, expires_at = create_access_token(
        user_id=user.id,
        session_id=session.id,
        farm_id=membership.farm_id,
        role=membership.role,
    )
    session.expires_at = expires_at
    db.commit()
    return TokenResponse(
        access_token=token,
        expires_at=expires_at,
        user_id=user.id,
        farm_id=membership.farm_id,
        role=membership.role,
    )


@router.get("/me", response_model=CurrentUserResponse)
def current_user(auth: Auth) -> CurrentUserResponse:
    return CurrentUserResponse(
        id=auth.user.id,
        email=auth.user.email,
        full_name=auth.user.full_name,
        farm_id=auth.membership.farm_id,
        role=auth.membership.role,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(auth: Auth, db: DbSession) -> None:
    auth.session.revoked_at = datetime.now(UTC)
    db.commit()
