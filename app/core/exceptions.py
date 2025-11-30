"""
app/core/exceptions.py
Exceptions personnalisées
"""

from fastapi import status


class DomaineBiniException(Exception):
    """Exception de base pour Domaine Bini"""

    def __init__(
            self,
            message: str,
            status_code: int = status.HTTP_400_BAD_REQUEST,
            error_code: str = "DOMAINE_BINI_ERROR",
            details: dict = None
    ):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class AuthenticationException(DomaineBiniException):
    """Exception d'authentification"""

    def __init__(self, message: str = "Authentification échouée", details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTHENTICATION_ERROR",
            details=details
        )


class AuthorizationException(DomaineBiniException):
    """Exception d'autorisation"""

    def __init__(self, message: str = "Accès non autorisé", details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="AUTHORIZATION_ERROR",
            details=details
        )


class NotFoundException(DomaineBiniException):
    """Exception ressource non trouvée"""

    def __init__(self, message: str = "Ressource non trouvée", details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="NOT_FOUND",
            details=details
        )


class ValidationException(DomaineBiniException):
    """Exception de validation"""

    def __init__(self, message: str = "Erreur de validation", details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
            details=details
        )


class PaymentException(DomaineBiniException):
    """Exception de paiement"""

    def __init__(self, message: str = "Erreur de paiement", details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            error_code="PAYMENT_ERROR",
            details=details
        )


class ReservationException(DomaineBiniException):
    """Exception de réservation"""

    def __init__(self, message: str = "Erreur de réservation", details: dict = None):
        super().__init__(
            message=message,
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="RESERVATION_ERROR",
            details=details
        )
