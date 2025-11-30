"""
app/core/dependencies.py
Dépendances FastAPI partagées
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional
from app.core.security import decode_token
from app.core.database import get_db
from app.core.exceptions import AuthenticationException

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    Obtenir l'utilisateur actuellement authentifié
    """
    credentials_exception = AuthenticationException(
        message="Impossible de valider les identifiants",
        details={"token": "invalid"}
    )

    payload = decode_token(token)
    if payload is None:
        raise credentials_exception

    user_id: str = payload.get("sub")
    email: str = payload.get("email")

    if user_id is None or email is None:
        raise credentials_exception

    # Vérifier que l'utilisateur existe dans la base de données
    db = get_db()
    user = await db.user.find_unique(where={"id": user_id})

    if user is None:
        raise credentials_exception

    if not user.isActive:
        raise AuthenticationException(
            message="Compte désactivé",
            details={"user_id": user_id}
        )

    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "is_verified": user.isVerified
    }


async def get_current_user_optional(
        token: Optional[str] = Depends(oauth2_scheme)
) -> Optional[dict]:
    """
    Obtenir l'utilisateur actuellement authentifié (optionnel)
    """
    if token is None:
        return None

    try:
        return await get_current_user(token)
    except AuthenticationException:
        return None


async def get_current_active_user(
        current_user: dict = Depends(get_current_user)
) -> dict:
    """
    Obtenir l'utilisateur actif actuellement authentifié
    """
    if not current_user.get("is_verified"):
        raise AuthenticationException(
            message="Email non vérifié",
            details={"user_id": current_user["id"]}
        )

    return current_user


def require_role(allowed_roles: list):
    """
    Dépendance pour vérifier le rôle de l'utilisateur
    """

    async def role_checker(current_user: dict = Depends(get_current_user)):
        if current_user["role"] not in allowed_roles:
            raise AuthorizationException(
                message="Permissions insuffisantes",
                details={
                    "required_roles": allowed_roles,
                    "user_role": current_user["role"]
                }
            )
        return current_user

    return role_checker