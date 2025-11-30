"""
app/models/user.py
Méthodes additionnelles pour le modèle User
"""

from typing import Optional, List
from datetime import datetime
from prisma import Prisma


class UserModel:
    """Méthodes utilitaires pour le modèle User"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_by_email(self, email: str):
        """Trouver un utilisateur par email"""
        return await self.db.user.find_unique(where={"email": email})

    async def find_active_users(self, skip: int = 0, take: int = 10):
        """Trouver les utilisateurs actifs"""
        return await self.db.user.find_many(
            where={"isActive": True},
            skip=skip,
            take=take,
            order_by={"createdAt": "desc"}
        )

    async def count_by_role(self, role: str) -> int:
        """Compter les utilisateurs par rôle"""
        return await self.db.user.count(where={"role": role})

    async def update_last_login(self, user_id: str):
        """Mettre à jour la dernière connexion"""
        return await self.db.user.update(
            where={"id": user_id},
            data={"lastLogin": datetime.utcnow()}
        )

    async def deactivate(self, user_id: str):
        """Désactiver un utilisateur"""
        return await self.db.user.update(
            where={"id": user_id},
            data={"isActive": False}
        )
