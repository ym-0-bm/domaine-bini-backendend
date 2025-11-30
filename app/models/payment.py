"""
app/models/payment.py
Méthodes additionnelles pour le modèle Payment
"""


class PaymentModel:
    """Méthodes utilitaires pour le modèle Payment"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_by_user(self, user_id: str, skip: int = 0, take: int = 10):
        """Trouver les paiements d'un utilisateur"""
        return await self.db.payment.find_many(
            where={"userId": user_id},
            skip=skip,
            take=take,
            order_by={"createdAt": "desc"},
            include={"reservation": {"include": {"site": True}}}
        )

    async def find_by_transaction_id(self, transaction_id: str):
        """Trouver un paiement par ID de transaction"""
        return await self.db.payment.find_unique(
            where={"transactionId": transaction_id}
        )

    async def get_total_spent(self, user_id: str) -> int:
        """Obtenir le total dépensé par un utilisateur"""
        result = await self.db.payment.aggregate(
            where={
                "userId": user_id,
                "status": "COMPLETED"
            },
            _sum={"amount": True}
        )
        return result._sum.get("amount") or 0

    async def count_successful(self, user_id: str) -> int:
        """Compter les paiements réussis"""
        return await self.db.payment.count(
            where={
                "userId": user_id,
                "status": "COMPLETED"
            }
        )