"""
app/core/middleware.py
Middlewares personnalisés
"""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
import time
import logging

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware pour logger les requêtes"""

    async def dispatch(self, request: Request, call_next):
        start_time = time.time()

        # Log de la requête
        logger.info(f"→ {request.method} {request.url.path}")

        # Traitement de la requête
        response = await call_next(request)

        # Calcul du temps de traitement
        process_time = time.time() - start_time

        # Log de la réponse
        logger.info(
            f"← {request.method} {request.url.path} "
            f"- {response.status_code} - {process_time:.3f}s"
        )

        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware pour limiter le taux de requêtes"""

    def __init__(self, app, calls: int = 100, period: int = 60):
        super().__init__(app)
        self.calls = calls
        self.period = period
        self.clients = {}

    async def dispatch(self, request: Request, call_next):
        # Implémentation simplifiée - à améliorer avec Redis
        client_ip = request.client.host
        current_time = time.time()

        if client_ip not in self.clients:
            self.clients[client_ip] = []

        # Nettoyer les anciennes requêtes
        self.clients[client_ip] = [
            t for t in self.clients[client_ip]
            if current_time - t < self.period
        ]

        # Vérifier la limite
        if len(self.clients[client_ip]) >= self.calls:
            return HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Trop de requêtes"
            )

        # Ajouter la requête actuelle
        self.clients[client_ip].append(current_time)

        return await call_next(request)
