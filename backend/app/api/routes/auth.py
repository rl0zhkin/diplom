from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials

from app.api.deps import bearer_scheme, get_current_user
from app.repositories.store import AuthError, store
from app.schemas import LoginRequest, Message, TokenResponse, User

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest) -> TokenResponse:
    """Authenticate by login and password (UC-1)."""
    try:
        token, expires_in = store.login(payload.login, payload.password)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return TokenResponse(access_token=token, expires_in=expires_in)


@router.post("/logout", response_model=Message)
def logout(credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)) -> Message:
    """Close the current session (UC-1)."""
    if credentials is not None:
        store.logout(credentials.credentials)
    return Message(message="Сессия закрыта")


@router.get("/me", response_model=User)
def me(user: User = Depends(get_current_user)) -> User:
    """Return the current user (UC-1)."""
    return user
