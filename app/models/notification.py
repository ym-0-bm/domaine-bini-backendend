"""
app/models/notification.py
Méthodes additionnelles pour le modèle Notification
"""


class NotificationModel:
    """Méthodes utilitaires pour le modèle Notification"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_unread(self, user_id: str, skip: int = 0, take: int = 20):
        """Trouver les notifications non lues"""
        return await self.db.notification.find_many(
            where={"userId": user_id, "isRead": False},
            skip=skip,
            take=take,
            order_by={"createdAt": "desc"}
        )

    async def count_unread(self, user_id: str) -> int:
        """Compter les notifications non lues"""
        return await self.db.notification.count(
            where={"userId": user_id, "isRead": False}
        )

    async def mark_all_as_read(self, user_id: str):
        """Marquer toutes les notifications comme lues"""
        return await self.db.notification.update_many(
            where={"userId": user_id, "isRead": False},
            data={"isRead": True, "readAt": datetime.utcnow()}
        )

    async def delete_old(self, days: int = 90):
        """Supprimer les anciennes notifications"""
        cutoff_date = datetime.utcnow() - timedelta(days=days)
        return await self.db.notification.delete_many(
            where={"createdAt": {"lt": cutoff_date}}
        )
