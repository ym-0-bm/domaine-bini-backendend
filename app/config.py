"""
app/config.py
Configuration centralisée de l'application
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """
    Configuration de l'application avec Pydantic Settings
    """


    # Application
    APP_NAME: str = "Domaine Bini API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    """
    # CinetPay
    CINETPAY_API_KEY: str
    CINETPAY_SITE_ID: str
    CINETPAY_SECRET_KEY: str
    CINETPAY_NOTIFY_URL: str
    CINETPAY_BASE_URL: str = "https://api-checkout.cinetpay.com/v2"
    """

    # Stripe
    STRIPE_SECRET_KEY: str
    STRIPE_PUBLISHABLE_KEY: str
    STRIPE_WEBHOOK_SECRET: str

    # Twilio
    TWILIO_ACCOUNT_SID: str
    TWILIO_AUTH_TOKEN: str
    TWILIO_PHONE_NUMBER: str

    # SendGrid
    SENDGRID_API_KEY: str
    SENDGRID_FROM_EMAIL: str
    SENDGRID_FROM_NAME: str = "Domaine Bini"

    # OneSignal
    ONESIGNAL_APP_ID: str
    ONESIGNAL_REST_API_KEY: str

    # OpenAI
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    OPENAI_TEMPERATURE: float = 0.7
    OPENAI_MAX_TOKENS: int = 1000

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 3600  # 1 heure

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "https://domainebini.ci",
        "https://www.domainebini.ci"
    ]

    # File Storage
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 10485760  # 10MB
    ALLOWED_IMAGE_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    ALLOWED_DOCUMENT_TYPES: List[str] = ["application/pdf"]

    # Email Templates
    FRONTEND_URL: str = "https://domainebini.ci"
    EMAIL_VERIFICATION_URL: str = "{}/verify-email?token={}"
    PASSWORD_RESET_URL: str = "{}/reset-password?token={}"

    # Pagination
    DEFAULT_PAGE_SIZE: int = 10
    MAX_PAGE_SIZE: int = 100

    # Loyalty Program
    POINTS_PER_VISIT: int = 100
    POINTS_PER_REVIEW: int = 50
    POINTS_PER_REFERRAL: int = 150

    # Loyalty Levels
    BRONZE_THRESHOLD: int = 0
    SILVER_THRESHOLD: int = 500
    GOLD_THRESHOLD: int = 1500
    PLATINUM_THRESHOLD: int = 5000

    # Cancellation Policies (hours before visit)
    FREE_CANCELLATION_HOURS: int = 48
    PARTIAL_REFUND_HOURS: int = 24
    CANCELLATION_FEE_PERCENTAGE: int = 20

    # QR Code
    QR_CODE_SIZE: int = 300
    QR_CODE_ERROR_CORRECTION: str = "H"

    # Chatbot
    CHATBOT_MAX_CONTEXT_LENGTH: int = 10
    CHATBOT_RESPONSE_TIMEOUT: int = 30  # seconds

    # Notifications
    NOTIFICATION_BATCH_SIZE: int = 100
    SMS_MAX_LENGTH: int = 160

    # Analytics
    ANALYTICS_RETENTION_DAYS: int = 365

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/domaine_bini.log"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000

    # Session
    SESSION_COOKIE_NAME: str = "domaine_bini_session"
    SESSION_MAX_AGE: int = 86400  # 24 hours

    # Weather API (optional)
    WEATHER_API_KEY: Optional[str] = None
    WEATHER_API_URL: str = "https://api.openweathermap.org/data/2.5"

    # Google Maps API (optional)
    GOOGLE_MAPS_API_KEY: Optional[str] = None

    # Sentry (Error Tracking)
    SENTRY_DSN: Optional[str] = None

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    """
    Fonction pour obtenir les paramètres de configuration
    Utilise lru_cache pour éviter de recharger à chaque appel
    """
    return Settings()


# Instance globale des settings
settings = get_settings()