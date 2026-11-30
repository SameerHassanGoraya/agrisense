from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models import FarmMembership, Role, User, UserSession

bearer_scheme = HTTPBearer(auto_error=False)
DbSession = Annotated[Session, Depends(get_db)]


@dataclass(frozen=True)
class AuthContext:
    user: User
    membership: FarmMembership
    session: UserSession



def get_auth_context(
    db: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> AuthContext:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload["sub"]
        session_id = payload["sid"]
        farm_id = payload["farm_id"]
    except (KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")

    session = db.scalar(select(UserSession).where(UserSession.id == session_id, UserSession.user_id == user_id))
    expires_at = None
    if session is not None:
        expires_at = (
            session.expires_at.replace(tzinfo=UTC)
            if session.expires_at.tzinfo is None
            else session.expires_at
        )
    if session is None or session.revoked_at is not None or expires_at is None or expires_at <= datetime.now(UTC):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session")

    user = db.scalar(select(User).where(User.id == user_id, User.is_active.is_(True)))
    membership = db.scalar(
        select(FarmMembership).where(
            FarmMembership.user_id == user_id,
            FarmMembership.farm_id == farm_id,
            FarmMembership.is_active.is_(True),
        )
    )
    if user is None or membership is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Farm access denied")
    return AuthContext(user=user, membership=membership, session=session)


Auth = Annotated[AuthContext, Depends(get_auth_context)]


def require_roles(*allowed_roles: Role | str) -> Callable:
    allowed = {str(role.value if isinstance(role, Role) else role) for role in allowed_roles}

    def dependency(auth: Auth) -> Auth:
        if auth.membership.role not in allowed:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return auth

    return dependency
