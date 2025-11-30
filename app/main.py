# main.py - Point d'entrée de l'API Domaine Bini
"""
app/main.py
Point d'entrée principal de l'application FastAPI
"""

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import time
import logging

from app.config import settings
from app.core.database import connect_db, disconnect_db
from app.core.exceptions import DomaineBiniException

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestion du cycle de vie de l'application
    """
    # Startup
    logger.info("🚀 Démarrage de l'application Domaine Bini API")
    await connect_db()
    logger.info("✅ Base de données connectée")

    yield

    # Shutdown
    logger.info("🛑 Arrêt de l'application")
    await disconnect_db()
    logger.info("✅ Base de données déconnectée")


# Création de l'application FastAPI
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.APP_VERSION,
    description="""
    ## API Domaine Bini - Plateforme d'Écotourisme

    API complète pour la gestion de réservations, paiements et expériences immersives
    sur les 11 sites touristiques du Domaine Bini en Côte d'Ivoire.

    ### Fonctionnalités principales:

    * **🔐 Authentification**: Inscription, connexion, OAuth
    * **🏞️ Sites touristiques**: Recherche, découverte, visites virtuelles
    * **📅 Réservations**: Réservation en ligne avec QR codes
    * **💳 Paiements**: Mobile Money, cartes bancaires (CinetPay, Stripe)
    * **🎯 Activités**: Activités nature et aventure
    * **👤 Gestion client**: Profils, préférences, historique
    * **📸 Multimédia**: Photos 360°, vidéos, audio-guides, VR
    * **🎁 Fidélité**: Points, badges, récompenses
    * **🔔 Notifications**: Email, SMS, Push
    * **📞 Support**: Centre d'appels, réclamations
    * **🤖 Chatbot IA**: Assistant intelligent 24/7
    * **📊 Analytics**: Tableaux de bord, recommandations IA

    ### Technologies:

    * **Backend**: FastAPI, Python 3.11+
    * **Base de données**: MongoDB avec Prisma
    * **Cache**: Redis
    * **Paiements**: CinetPay (Mobile Money), Stripe (Cartes)
    * **IA**: OpenAI GPT-4 pour chatbot et analyses
    * **Notifications**: Twilio (SMS), SendGrid (Email), OneSignal (Push)

    ---

    **Documentation interactive**: [Swagger UI](/docs) | [ReDoc](/redoc)
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# ============================================
# MIDDLEWARE
# ============================================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Compression GZIP
app.add_middleware(GZipMiddleware, minimum_size=1000)


# Middleware de logging des requêtes
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    # Traitement de la requête
    response = await call_next(request)

    # Calcul du temps de traitement
    process_time = time.time() - start_time

    # Logging
    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Time: {process_time:.3f}s"
    )

    # Ajout du header de temps de traitement
    response.headers["X-Process-Time"] = str(process_time)

    return response


# ============================================
# GESTIONNAIRES D'ERREURS
# ============================================

@app.exception_handler(DomaineBiniException)
async def domaine_bini_exception_handler(request: Request, exc: DomaineBiniException):
    """
    Gestionnaire d'exceptions personnalisées
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.error_code,
                "message": exc.message,
                "details": exc.details
            }
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Gestionnaire d'erreurs de validation Pydantic
    """
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Erreur de validation des données",
                "details": exc.errors()
            }
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Gestionnaire d'erreurs génériques
    """
    logger.error(f"Erreur non gérée: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "Une erreur interne s'est produite",
                "details": str(exc) if settings.DEBUG else None
            }
        }
    )


# ============================================
# ROUTES DE BASE
# ============================================

@app.get("/", tags=["Root"])
async def root():
    """
    Route racine de l'API
    """
    return {
        "success": True,
        "message": "Bienvenue sur l'API Domaine Bini",
        "version": settings.APP_VERSION,
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        },
        "api_base": "/api/v1"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Vérification de la santé de l'API
    """
    return {
        "success": True,
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


@app.get("/api/v1", tags=["Root"])
async def api_root():
    """
    Route racine de l'API v1
    """
    return {
        "success": True,
        "version": "1.0.0",
        "endpoints": {
            "auth": "/api/v1/auth",
            "sites": "/api/v1/sites",
            "reservations": "/api/v1/reservations",
            "payments": "/api/v1/payments",
            "activities": "/api/v1/activities",
            "clients": "/api/v1/clients",
            "multimedia": "/api/v1/multimedia",
            "loyalty": "/api/v1/loyalty",
            "notifications": "/api/v1/notifications",
            "call_center": "/api/v1/call-center",
            "chatbot": "/api/v1/chatbot",
            "analytics": "/api/v1/analytics"
        }
    }


# ============================================
# INCLUSION DES ROUTERS
# ============================================

app.include_router(
    api_router,
    prefix="/api/v1"
)


# ============================================
# ÉVÉNEMENTS DE L'APPLICATION
# ============================================

@app.on_event("startup")
async def startup_event():
    """
    Événements au démarrage de l'application
    """
    logger.info("=" * 50)
    logger.info(f"🌟 {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"🌍 Environnement: {settings.ENVIRONMENT}")
    logger.info(f"🐛 Debug: {settings.DEBUG}")
    logger.info("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    """
    Événements à l'arrêt de l'application
    """
    logger.info("=" * 50)
    logger.info("👋 Arrêt de l'application")
    logger.info("=" * 50)


# ============================================
# MÉTADONNÉES POUR DOCUMENTATION
# ============================================

tags_metadata = [
    {
        "name": "Authentification",
        "description": "Gestion de l'authentification et des comptes utilisateurs",
    },
    {
        "name": "Sites Touristiques",
        "description": "Découverte et recherche des 11 sites du Domaine Bini",
    },
    {
        "name": "Réservations",
        "description": "Création et gestion des réservations en ligne",
    },
    {
        "name": "Paiements",
        "description": "Paiements sécurisés via Mobile Money et cartes bancaires",
    },
    {
        "name": "Activités",
        "description": "Activités nature et aventure proposées sur les sites",
    },
    {
        "name": "Clients/CRM",
        "description": "Gestion des profils clients et préférences",
    },
    {
        "name": "Contenus Multimédia",
        "description": "Photos 360°, vidéos, audio-guides et visites virtuelles",
    },
    {
        "name": "Programme de Fidélité",
        "description": "Points, badges, récompenses et avantages membres",
    },
    {
        "name": "Notifications",
        "description": "Gestion des notifications email, SMS et push",
    },
    {
        "name": "Centre d'Appels",
        "description": "Support client, réclamations et assistance",
    },
    {
        "name": "Chatbot IA",
        "description": "Assistant virtuel intelligent disponible 24/7",
    },
    {
        "name": "Analytics & Dashboard",
        "description": "Tableaux de bord, statistiques et recommandations IA",
    },
]

app.openapi_tags = tags_metadata

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )