# routers/auth.py - Gestion Authentification
from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from typing import Optional
from datetime import timedelta

from app.schemas.user import (
    UserCreate,
    UserResponse,
    Token,
    TokenRefresh,
    PasswordResetRequest,
    PasswordReset,
    OAuthProvider
)
from app.services.auth_service import AuthService
from app.core.security import create_access_token, create_refresh_token
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
        user_data: UserCreate,
        auth_service: AuthService = Depends()
):
    """
    Inscription d'un nouvel utilisateur

    - **email**: Adresse email unique
    - **password**: Mot de passe (min 8 caractères)
    - **first_name**: Prénom
    - **last_name**: Nom
    - **phone**: Numéro de téléphone
    """
    try:
        user = await auth_service.register_user(user_data)

        # Générer les tokens
        access_token = create_access_token(
            data={"sub": user.id, "email": user.email}
        )
        refresh_token = create_refresh_token(
            data={"sub": user.id}
        )

        return {
            "user": user,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
async def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        auth_service: AuthService = Depends()
):
    """
    Connexion d'un utilisateur existant

    - **username**: Email de l'utilisateur
    - **password**: Mot de passe
    """
    user = await auth_service.authenticate_user(
        email=form_data.username,
        password=form_data.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Générer les tokens
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email}
    )
    refresh_token = create_refresh_token(
        data={"sub": user.id}
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "user": user
    }


@router.post("/refresh", response_model=Token)
async def refresh_token(
        token_data: TokenRefresh,
        auth_service: AuthService = Depends()
):
    """
    Rafraîchir le token d'accès

    - **refresh_token**: Token de rafraîchissement valide
    """
    try:
        new_tokens = await auth_service.refresh_access_token(
            token_data.refresh_token
        )
        return new_tokens
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
        current_user: dict = Depends(auth_service.get_current_user),
        auth_service: AuthService = Depends()
):
    """
    Déconnexion de l'utilisateur
    Invalide le token de rafraîchissement
    """
    await auth_service.logout_user(current_user["id"])
    return {"message": "Déconnexion réussie"}


@router.get("/oauth/{provider}")
async def oauth_login(
        provider: OAuthProvider,
        auth_service: AuthService = Depends()
):
    """
    Initier la connexion OAuth

    - **provider**: google ou facebook
    """
    authorization_url = await auth_service.get_oauth_authorization_url(provider)
    return {"authorization_url": authorization_url}


@router.post("/oauth/{provider}/callback", response_model=Token)
async def oauth_callback(
        provider: OAuthProvider,
        code: str = Body(...),
        auth_service: AuthService = Depends()
):
    """
    Callback OAuth après autorisation

    - **provider**: google ou facebook
    - **code**: Code d'autorisation
    """
    try:
        user, tokens = await auth_service.handle_oauth_callback(provider, code)
        return tokens
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/forgot-password", status_code=status.HTTP_200_OK)
async def forgot_password(
        request: PasswordResetRequest,
        auth_service: AuthService = Depends()
):
    """
    Demander un email de réinitialisation de mot de passe

    - **email**: Email du compte
    """
    await auth_service.request_password_reset(request.email)
    return {
        "message": "Si un compte existe avec cet email, un lien de réinitialisation a été envoyé"
    }


@router.post("/reset-password", status_code=status.HTTP_200_OK)
async def reset_password(
        reset_data: PasswordReset,
        auth_service: AuthService = Depends()
):
    """
    Réinitialiser le mot de passe

    - **token**: Token de réinitialisation
    - **new_password**: Nouveau mot de passe
    """
    try:
        await auth_service.reset_password(
            reset_data.token,
            reset_data.new_password
        )
        return {"message": "Mot de passe réinitialisé avec succès"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/verify-email", status_code=status.HTTP_200_OK)
async def verify_email(
        token: str = Body(..., embed=True),
        auth_service: AuthService = Depends()
):
    """
    Vérifier l'adresse email

    - **token**: Token de vérification
    """
    try:
        await auth_service.verify_email(token)
        return {"message": "Email vérifié avec succès"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/resend-verification", status_code=status.HTTP_200_OK)
async def resend_verification(
        email: str = Body(..., embed=True),
        auth_service: AuthService = Depends()
):
    """
    Renvoyer l'email de vérification

    - **email**: Email du compte
    """
    await auth_service.resend_verification_email(email)
    return {"message": "Email de vérification renvoyé"}