"""
app/models/loyalty.py
Méthodes additionnelles pour le modèle LoyaltyProfile
"""


class LoyaltyModel:
    """Méthodes utilitaires pour le modèle LoyaltyProfile"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_by_user(self, user_id: str):
        """Trouver le profil de fidélité d'un utilisateur"""
        return await self.db.loyaltyprofile.find_unique(
            where={"userId": user_id}
        )

    async def find_by_referral_code(self, referral_code: str):
        """Trouver un profil par code de parrainage"""
        return await self.db.loyaltyprofile.find_unique(
            where={"referralCode": referral_code}
        )

    async def add_points(
            self,
            profile_id: str,
            points: int,
            description: str,
            source: Optional[str] = None
    ):
        """Ajouter des points"""
        # Mettre à jour le profil
        profile = await self.db.loyaltyprofile.update(
            where={"id": profile_id},
            data={
                "points": {"increment": points},
                "lifetimePoints": {"increment": points}
            }
        )

        # Créer une transaction
        await self.db.loyaltytransaction.create(
            data={
                "loyaltyProfileId": profile_id,
                "points": points,
                "type": "EARNED",
                "description": description,
                "source": source
            }
        )

        # Vérifier et mettre à jour le niveau
        await self._update_level(profile)

        return profile

    async def spend_points(
            self,
            profile_id: str,
            points: int,
            description: str
    ):
        """Dépenser des points"""
        profile = await self.db.loyaltyprofile.find_unique(
            where={"id": profile_id}
        )

        if profile.points < points:
            raise ValueError("Points insuffisants")

        # Mettre à jour le profil
        updated_profile = await self.db.loyaltyprofile.update(
            where={"id": profile_id},
            data={"points": {"decrement": points}}
        )

        # Créer une transaction
        await self.db.loyaltytransaction.create(
            data={
                "loyaltyProfileId": profile_id,
                "points": points,
                "type": "SPENT",
                "description": description
            }
        )

        return updated_profile

    async def _update_level(self, profile):
        """Mettre à jour le niveau de fidélité"""
        from app.config import settings

        new_level = None
        if profile.lifetimePoints >= settings.PLATINUM_THRESHOLD:
            new_level = "PLATINUM"
        elif profile.lifetimePoints >= settings.GOLD_THRESHOLD:
            new_level = "GOLD"
        elif profile.lifetimePoints >= settings.SILVER_THRESHOLD:
            new_level = "SILVER"
        else:
            new_level = "BRONZE"

        if new_level != profile.level:
            await self.db.loyaltyprofile.update(
                where={"id": profile.id},
                data={"level": new_level}
            )
