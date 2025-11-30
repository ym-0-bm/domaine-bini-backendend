# app/routers/__init__.py
"""
app/routers/__init__.py
Regroupement de tous les routers de l'application
"""

from fastapi import APIRouter
from app.routers import (
    auth,
    sites,
    reservations,
    payments,
    activities,
    clients,
    multimedia,
    loyalty,
    notifications,
    call_center,
    chatbot,
    analytics
)

# Router principal qui regroupe tous les sous-routers
api_router = APIRouter()

# Inclusion de tous les routers avec leur préfixe
api_router.include_router(
    auth.router,
    tags=["Authentification"]
)

api_router.include_router(
    sites.router,
    tags=["Sites Touristiques"]
)

api_router.include_router(
    reservations.router,
    tags=["Réservations"]
)

api_router.include_router(
    payments.router,
    tags=["Paiements"]
)

api_router.include_router(
    activities.router,
    tags=["Activités"]
)

api_router.include_router(
    clients.router,
    tags=["Clients/CRM"]
)

api_router.include_router(
    multimedia.router,
    tags=["Contenus Multimédia"]
)

api_router.include_router(
    loyalty.router,
    tags=["Programme de Fidélité"]
)

api_router.include_router(
    notifications.router,
    tags=["Notifications"]
)

api_router.include_router(
    call_center.router,
    tags=["Centre d'Appels"]
)

api_router.include_router(
    chatbot.router,
    tags=["Chatbot IA"]
)

api_router.include_router(
    analytics.router,
    tags=["Analytics & Dashboard"]
)

__all__ = ["api_router"]