"""
app/core/database.py
Gestion de la connexion à la base de données
"""

from prisma import Prisma
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Instance globale du client Prisma
db: Optional[Prisma] = None


async def connect_db():
    """Connexion à la base de données"""
    global db
    try:
        db = Prisma()
        await db.connect()
        logger.info("✅ Connexion à la base de données établie")
    except Exception as e:
        logger.error(f"❌ Erreur de connexion à la base de données: {e}")
        raise


async def disconnect_db():
    """Déconnexion de la base de données"""
    global db
    if db:
        await db.disconnect()
        logger.info("✅ Déconnexion de la base de données")


def get_db() -> Prisma:
    """Obtenir l'instance de la base de données"""
    if db is None:
        raise RuntimeError("Database not connected. Call connect_db() first.")
    return db