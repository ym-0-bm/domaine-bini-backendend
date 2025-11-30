"""
app/services/auth_service.py
Service pour l'authentification des utilisateurs
"""

from typing import Optional, Dict
from datetime import datetime, timedelta
import secrets

from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token
)
from app.core.exceptions import (
    AuthenticationException,
    ValidationException,
    NotFoundException
)
from app.schemas.user import UserCreate, UserResponse
from app.config import settings


class AuthService:
    """Service de gestion de l'authentification"""

    def __init__(self):
        self.db = get_db()

    async def register_user(self, user_data: UserCreate) -> UserResponse:
        """
        Enregistrer un nouvel utilisateur
        """
        # Vérifier si l'email existe déjà
        existing_user = await self.db.user.find_unique(
            where={"email": user_data.email}
        )

        if existing_user:
            raise ValidationException(
                message="Cet email est déjà utilisé",
                details={"email": user_data.email}
            )

        # Hasher le mot de passe
        hashed_password = get_password_hash(user_data.password)

        # Générer un token de vérification
        verification_token = secrets.token_urlsafe(32)

        # Créer l'utilisateur
        user = await self.db.user.create(
            data={
                "email": user_data.email,
                "password": hashed_password,
                "firstName": user_data.firstName,
                "lastName": user_data.lastName,
                "phone": user_data.phone,
                "verificationToken": verification_token,
                "role": "CLIENT"
            }
        )

        # Créer le profil client et le profil de fidélité
        await self._create_client_profile(user.id)
        await self._create_loyalty_profile(user.id)

        # Envoyer l'email de vérification
        await self._send_verification_email(user.email, verification_token)

        return UserResponse.model_validate(user)

    async def authenticate_user(
            self,
            email: str,
            password: str
    ) -> Optional[UserResponse]:
        """
        Authentifier un utilisateur
        """
        user = await self.db.user.find_unique(where={"email": email})

        if not user:
            return None

        if not verify_password(password, user.password):
            return None

        # Mettre à jour la date de dernière connexion
        await self.db.user.update(
            where={"id": user.id},
            data={"lastLogin": datetime.utcnow()}
        )

        return UserResponse.model_validate(user)

    async def refresh_access_token(self, refresh_token: str) -> Dict:
        """
        Rafraîchir le token d'accès
        """
        payload = decode_token(refresh_token)

        if not payload or payload.get("type") != "refresh":
            raise AuthenticationException(
                message="Token de rafraîchissement invalide"
            )

        user_id = payload.get("sub")
        user = await self.db.user.find_unique(where={"id": user_id})

        if not user or not user.isActive:
            raise AuthenticationException(
                message="Utilisateur invalide ou inactif"
            )

        # Créer de nouveaux tokens
        access_token = create_access_token(
            data={"sub": user.id, "email": user.email}
        )
        new_refresh_token = create_refresh_token(data={"sub": user.id})

        return {
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }

    async def logout_user(self, user_id: str):
        """
        Déconnecter un utilisateur
        """
        # Dans une implémentation complète, on invaliderait le token
        # Pour l'instant, on ne fait rien côté serveur
        pass

    async def request_password_reset(self, email: str):
        """
        Demander une réinitialisation de mot de passe
        """
        user = await self.db.user.find_unique(where={"email": email})

        if not user:
            # Ne pas révéler si l'email existe ou non
            return

        # Générer un token de réinitialisation
        reset_token = secrets.token_urlsafe(32)
        reset_expires = datetime.utcnow() + timedelta(hours=1)

        # Sauvegarder le token
        await self.db.user.update(
            where={"id": user.id},
            data={
                "resetPasswordToken": reset_token,
                "resetPasswordExpires": reset_expires
            }
        )

        # Envoyer l'email de réinitialisation
        await self._send_password_reset_email(user.email, reset_token)

    async def reset_password(self, token: str, new_password: str):
        """
        Réinitialiser le mot de passe
        """
        user = await self.db.user.find_first(
            where={
                "resetPasswordToken": token,
                "resetPasswordExpires": {"gt": datetime.utcnow()}
            }
        )

        if not user:
            raise ValidationException(
                message="Token de réinitialisation invalide ou expiré"
            )

        # Hasher le nouveau mot de passe
        hashed_password = get_password_hash(new_password)

        # Mettre à jour le mot de passe
        await self.db.user.update(
            where={"id": user.id},
            data={
                "password": hashed_password,
                "resetPasswordToken": None,
                "resetPasswordExpires": None
            }
        )

    async def verify_email(self, token: str):
        """
        Vérifier l'adresse email
        """
        user = await self.db.user.find_first(
            where={"verificationToken": token}
        )

        if not user:
            raise ValidationException(
                message="Token de vérification invalide"
            )

        await self.db.user.update(
            where={"id": user.id},
            data={
                "isVerified": True,
                "verificationToken": None
            }
        )

    async def resend_verification_email(self, email: str):
        """
        Renvoyer l'email de vérification
        """
        user = await self.db.user.find_unique(where={"email": email})

        if not user:
            return

        if user.isVerified:
            return

        # Générer un nouveau token
        verification_token = secrets.token_urlsafe(32)

        await self.db.user.update(
            where={"id": user.id},
            data={"verificationToken": verification_token}
        )

        await self._send_verification_email(user.email, verification_token)

    async def get_oauth_authorization_url(self, provider: str) -> str:
        """
        Obtenir l'URL d'autorisation OAuth
        """
        # Implémentation simplifiée
        # Dans une vraie app, utiliser authlib ou similaire
        if provider == "google":
            return "https://accounts.google.com/o/oauth2/v2/auth"
        elif provider == "facebook":
            return "https://www.facebook.com/v12.0/dialog/oauth"
        else:
            raise ValidationException(
                message=f"Fournisseur OAuth non supporté: {provider}"
            )

    async def handle_oauth_callback(
            self,
            provider: str,
            code: str
    ) -> tuple[UserResponse, Dict]:
        """
        Gérer le callback OAuth
        """
        # Implémentation simplifiée
        # Dans une vraie app, échanger le code contre un token
        # et récupérer les infos utilisateur
        raise NotImplementedError("OAuth callback not implemented")

    # Méthodes privées

    async def _create_client_profile(self, user_id: str):
        """Créer le profil client"""
        await self.db.clientprofile.create(
            data={"userId": user_id}
        )

    async def _create_loyalty_profile(self, user_id: str):
        """Créer le profil de fidélité"""
        referral_code = secrets.token_urlsafe(8)

        await self.db.loyaltyprofile.create(
            data={
                "userId": user_id,
                "referralCode": referral_code
            }
        )

    async def _send_verification_email(self, email: str, token: str):
        """Envoyer l'email de vérification"""
        # Implémentation avec SendGrid
        verification_url = settings.EMAIL_VERIFICATION_URL.format(
            settings.FRONTEND_URL,
            token
        )
        # TODO: Implémenter l'envoi d'email
        pass

    async def _send_password_reset_email(self, email: str, token: str):
        """Envoyer l'email de réinitialisation"""
        # Implémentation avec SendGrid
        reset_url = settings.PASSWORD_RESET_URL.format(
            settings.FRONTEND_URL,
            token
        )
        # TODO: Implémenter l'envoi d'email
        pass