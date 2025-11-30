"""
app/models/review.py
Méthodes additionnelles pour le modèle Review
"""


class ReviewModel:
    """Méthodes utilitaires pour le modèle Review"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_by_site(
            self,
            site_id: str,
            rating_filter: Optional[int] = None,
            skip: int = 0,
            take: int = 10
    ):
        """Trouver les avis d'un site"""
        where_clause = {"siteId": site_id, "isReported": False}
        if rating_filter:
            where_clause["rating"] = rating_filter

        return await self.db.review.find_many(
            where=where_clause,
            skip=skip,
            take=take,
            order_by={"createdAt": "desc"},
            include={"user": True}
        )

    async def get_average_rating(self, site_id: str) -> float:
        """Obtenir la note moyenne d'un site"""
        result = await self.db.review.aggregate(
            where={"siteId": site_id},
            _avg={"rating": True}
        )
        return result._avg.get("rating") or 0.0

    async def increment_helpful(self, review_id: str):
        """Incrémenter le compteur d'utilité"""
        return await self.db.review.update(
            where={"id": review_id},
            data={"helpfulCount": {"increment": 1}}
        )
