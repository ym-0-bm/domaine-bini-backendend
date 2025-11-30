"""
app/models/conversation.py
Méthodes additionnelles pour le modèle Conversation
"""


class ConversationModel:
    """Méthodes utilitaires pour le modèle Conversation"""

    def __init__(self, db: Prisma):
        self.db = db

    async def find_by_session(self, session_id: str):
        """Trouver une conversation par session"""
        return await self.db.conversation.find_unique(
            where={"sessionId": session_id}
        )

    async def find_active_by_user(self, user_id: str):
        """Trouver les conversations actives d'un utilisateur"""
        return await self.db.conversation.find_many(
            where={
                "userId": user_id,
                "status": "ACTIVE"
            },
            order_by={"updatedAt": "desc"}
        )

    async def add_message(
            self,
            conversation_id: str,
            message: dict
    ):
        """Ajouter un message à une conversation"""
        conversation = await self.db.conversation.find_unique(
            where={"id": conversation_id}
        )

        messages = conversation.messages or []
        messages.append(message)

        return await self.db.conversation.update(
            where={"id": conversation_id},
            data={
                "messages": messages,
                "updatedAt": datetime.utcnow()
            }
        )