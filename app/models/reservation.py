"""
app/models/reservation.py
Méthodes additionnelles pour le modèle Reservation
"""


class ReservationModel:
    """Méthodes utilitaires pour le modèle Reservation"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_by_user(
            self,
            user_id: str,
            status: Optional[str] = None,
            skip: int = 0,
            take: int = 10
    ):
        """Trouver les réservations d'un utilisateur"""
        where_clause = {"userId": user_id}
        if status:
            where_clause["status"] = status

        return await self.db.reservation.find_many(
            where=where_clause,
            skip=skip,
            take=take,
            order_by={"visitDate": "desc"},
            include={"site": True, "payment": True}
        )

    async def find_upcoming(self, user_id: str, limit: int = 5):
        """Trouver les prochaines réservations"""
        return await self.db.reservation.find_many(
            where={
                "userId": user_id,
                "status": {"in": ["PENDING", "CONFIRMED"]},
                "visitDate": {"gte": datetime.utcnow()}
            },
            take=limit,
            order_by={"visitDate": "asc"},
            include={"site": True}
        )

    async def find_by_number(self, reservation_number: str):
        """Trouver une réservation par numéro"""
        return await self.db.reservation.find_unique(
            where={"reservationNumber": reservation_number},
            include={"site": True, "user": True, "payment": True}
        )

    async def count_by_site(self, site_id: str, start_date: datetime, end_date: datetime) -> int:
        """Compter les réservations d'un site sur une période"""
        return await self.db.reservation.count(
            where={
                "siteId": site_id,
                "visitDate": {"gte": start_date, "lte": end_date},
                "status": {"in": ["CONFIRMED", "COMPLETED"]}
            }
        )