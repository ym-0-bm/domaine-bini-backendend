"""
app/models/site.py
Méthodes additionnelles pour le modèle Site
"""


class SiteModel:
    """Méthodes utilitaires pour le modèle Site"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_by_slug(self, slug: str):
        """Trouver un site par slug"""
        return await self.db.site.find_unique(where={"slug": slug})

    async def find_by_region(self, region: str, skip: int = 0, take: int = 10):
        """Trouver les sites par région"""
        return await self.db.site.find_many(
            where={"region": region, "isActive": True},
            skip=skip,
            take=take
        )

    async def find_featured(self, limit: int = 6):
        """Trouver les sites mis en avant"""
        return await self.db.site.find_many(
            where={"isFeatured": True, "isActive": True},
            take=limit,
            order_by={"rating": "desc"}
        )

    async def search(self, query: str, skip: int = 0, take: int = 10):
        """Rechercher des sites"""
        return await self.db.site.find_many(
            where={
                "OR": [
                    {"name": {"contains": query, "mode": "insensitive"}},
                    {"description": {"contains": query, "mode": "insensitive"}},
                    {"region": {"contains": query, "mode": "insensitive"}}
                ],
                "isActive": True
            },
            skip=skip,
            take=take
        )

    async def update_rating(self, site_id: str, new_rating: float, review_count: int):
        """Mettre à jour la note d'un site"""
        return await self.db.site.update(
            where={"id": site_id},
            data={
                "rating": new_rating,
                "reviewCount": review_count
            }
        )

