"""
app/schemas/reservation.py
Schémas Pydantic adaptés pour le format JSON du frontend
"""

from pydantic import BaseModel, Field, validator, EmailStr
from typing import Optional, List
from datetime import datetime, date, time
from enum import Enum


class ReservationStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CHECKED_IN = "CHECKED_IN"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"


# ============================================
# SCHÉMAS POUR LE FORMAT FRONTEND
# ============================================

class FrontendSiteInfo(BaseModel):
    """Informations du site depuis le frontend"""
    id: int
    name: str
    region: str
    price: int


class FrontendVisitorInfo(BaseModel):
    """Informations du visiteur depuis le frontend"""
    name: str
    email: EmailStr
    phone: str
    country: str
    city: str

    @validator("phone")
    def validate_phone(cls, v):
        # Nettoyer le numéro de téléphone
        cleaned = v.replace(" ", "").replace("-", "")
        return cleaned


class FrontendActivityInfo(BaseModel):
    """Information d'une activité depuis le frontend"""
    id: int
    name: str
    duration: str


class FrontendBookingInfo(BaseModel):
    """Informations de réservation depuis le frontend"""
    date: str  # Format: "2025-03-10"
    time: str  # Format: "14:00"
    guestCount: int = Field(..., alias="guestCount", ge=1, le=50)
    activities: List[FrontendActivityInfo]
    totalPrice: int = Field(..., alias="totalPrice")

    class Config:
        populate_by_name = True

    @validator("date")
    def validate_date(cls, v):
        try:
            parsed_date = datetime.strptime(v, "%Y-%m-%d").date()
            if parsed_date < date.today():
                raise ValueError("La date de réservation doit être dans le futur")
            return v
        except ValueError as e:
            raise ValueError(f"Format de date invalide. Utilisez YYYY-MM-DD: {str(e)}")

    @validator("time")
    def validate_time(cls, v):
        try:
            datetime.strptime(v, "%H:%M")
            return v
        except ValueError:
            raise ValueError("Format d'heure invalide. Utilisez HH:MM")


class FrontendPaymentInfo(BaseModel):
    """Informations de paiement depuis le frontend"""
    method: str  # "mobile" ou "card"
    provider: str  # "Wave", "Orange Money", "MTN Money", "Stripe", etc.
    status: str  # "completed", "pending", "failed"


class FrontendReservationRequest(BaseModel):
    """
    Schéma pour accepter la réservation depuis le frontend
    Format exact du JSON envoyé par le frontend
    """
    reference: str
    timestamp: str
    site: FrontendSiteInfo
    visitor: FrontendVisitorInfo
    booking: FrontendBookingInfo
    payment: FrontendPaymentInfo

    @validator("timestamp")
    def validate_timestamp(cls, v):
        try:
            datetime.fromisoformat(v.replace("Z", "+00:00"))
            return v
        except ValueError:
            raise ValueError("Format de timestamp invalide")


# ============================================
# SCHÉMAS DE TRANSFORMATION INTERNE
# ============================================

class ProcessedReservationData(BaseModel):
    """
    Données transformées pour le système interne
    """
    # Référence externe
    externalReference: str = Field(..., alias="external_reference")

    # Utilisateur
    userEmail: str = Field(..., alias="user_email")
    userName: str = Field(..., alias="user_name")
    userPhone: str = Field(..., alias="user_phone")
    userCity: str = Field(..., alias="user_city")
    userCountry: str = Field(..., alias="user_country")

    # Site
    siteId: str = Field(..., alias="site_id")
    siteName: str = Field(..., alias="site_name")

    # Réservation
    visitDate: datetime = Field(..., alias="visit_date")
    visitTime: str = Field(..., alias="visit_time")
    guests: int

    # Activités
    activityIds: List[str] = Field(..., alias="activity_ids")
    activityNames: List[str] = Field(..., alias="activity_names")

    # Montant
    totalAmount: int = Field(..., alias="total_amount")

    # Paiement
    paymentMethod: str = Field(..., alias="payment_method")
    paymentProvider: str = Field(..., alias="payment_provider")
    paymentStatus: str = Field(..., alias="payment_status")

    class Config:
        populate_by_name = True


# ============================================
# SCHÉMAS DE RÉPONSE
# ============================================

class ReservationResponse(BaseModel):
    """Réponse après création de réservation"""
    id: str
    reservationNumber: str = Field(..., alias="reservation_number")
    externalReference: str = Field(..., alias="external_reference")
    userId: str = Field(..., alias="user_id")
    siteId: str = Field(..., alias="site_id")
    visitDate: datetime = Field(..., alias="visit_date")
    guests: int
    status: ReservationStatus
    totalAmount: int = Field(..., alias="total_amount")
    qrCode: Optional[str] = Field(None, alias="qr_code")
    createdAt: datetime = Field(..., alias="created_at")

    class Config:
        populate_by_name = True
        from_attributes = True


class FrontendReservationResponse(BaseModel):
    """
    Réponse formatée pour le frontend
    """
    success: bool
    message: str
    data: dict

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Réservation créée avec succès",
                "data": {
                    "reservation_id": "6789abc123def456",
                    "reservation_number": "DB20250215ABCD1234",
                    "external_reference": "BINI-6L92K1X9Q2",
                    "status": "CONFIRMED",
                    "qr_code": "data:image/png;base64,iVBORw0KGgoAAAANS...",
                    "visitor": {
                        "name": "Jean Dupont",
                        "email": "jean@example.com"
                    },
                    "booking": {
                        "site": "Bini Forêt",
                        "date": "2025-03-10",
                        "time": "14:00",
                        "guests": 4
                    },
                    "payment": {
                        "total": 200000,
                        "currency": "FCFA",
                        "status": "completed"
                    },
                    "next_steps": [
                        "Vous recevrez un email de confirmation",
                        "Présentez votre QR code le jour de la visite",
                        "Arrivez 15 minutes avant l'heure prévue"
                    ]
                }
            }
        }


# ============================================
# SCHÉMAS CLASSIQUES (CONSERVÉS)
# ============================================

class ReservationCreate(BaseModel):
    """Schéma classique pour création interne"""
    siteId: str = Field(..., alias="site_id")
    date: date
    slotId: str = Field(..., alias="slot_id")
    guests: int = Field(..., ge=1, le=50)
    activities: List[str] = []
    specialRequests: Optional[str] = Field(None, max_length=500, alias="special_requests")

    @validator("date")
    def validate_date(cls, v):
        if v < date.today():
            raise ValueError("La date de réservation doit être dans le futur")
        return v

    class Config:
        populate_by_name = True


class ReservationUpdate(BaseModel):
    """Schéma pour modification de réservation"""
    date: Optional[date] = None
    slotId: Optional[str] = Field(None, alias="slot_id")
    guests: Optional[int] = Field(None, ge=1, le=50)
    activities: Optional[List[str]] = None
    specialRequests: Optional[str] = Field(None, alias="special_requests")

    class Config:
        populate_by_name = True


class ReservationDetailResponse(ReservationResponse):
    """Réponse détaillée d'une réservation"""
    slotId: str = Field(..., alias="slot_id")
    activities: List[str]
    specialRequests: Optional[str] = Field(None, alias="special_requests")
    checkInTime: Optional[datetime] = Field(None, alias="check_in_time")
    checkOutTime: Optional[datetime] = Field(None, alias="check_out_time")
    cancellationReason: Optional[str] = Field(None, alias="cancellation_reason")
    cancelledAt: Optional[datetime] = Field(None, alias="cancelled_at")
    updatedAt: datetime = Field(..., alias="updated_at")
    site: Optional[dict] = None
    slot: Optional[dict] = None
    payment: Optional[dict] = None

    class Config:
        populate_by_name = True
        from_attributes = True


class ReservationListResponse(BaseModel):
    """Liste de réservations"""
    reservations: List[ReservationResponse]
    total: int
    page: int
    limit: int

    class Config:
        populate_by_name = True


class QRCodeVerification(BaseModel):
    """Vérification de QR code"""
    qrCode: str = Field(..., alias="qr_code")

    class Config:
        populate_by_name = True


class QRCodeVerificationResponse(BaseModel):
    """Réponse de vérification QR code"""
    valid: bool
    reservation: Optional[ReservationDetailResponse] = None
    message: str


class CancellationResponse(BaseModel):
    """Réponse d'annulation"""
    message: str
    refundAmount: int = Field(..., alias="refund_amount")
    cancellationFee: int = Field(..., alias="cancellation_fee")
    refundStatus: str = Field(..., alias="refund_status")

    class Config:
        populate_by_name = True


class ModificationEligibility(BaseModel):
    """Éligibilité à la modification"""
    canModify: bool = Field(..., alias="can_modify")
    reason: Optional[str] = None
    deadlineHours: Optional[int] = Field(None, alias="deadline_hours")
    modificationFee: int = Field(..., alias="modification_fee")

    class Config:
        populate_by_name = True


class CancellationEligibility(BaseModel):
    """Éligibilité à l'annulation"""
    canCancel: bool = Field(..., alias="can_cancel")
    reason: Optional[str] = None
    refundPercentage: int = Field(..., alias="refund_percentage")
    cancellationFee: int = Field(..., alias="cancellation_fee")
    deadlineHours: Optional[int] = Field(None, alias="deadline_hours")

    class Config:
        populate_by_name = True


class ReservationStatistics(BaseModel):
    """Statistiques de réservations"""
    totalReservations: int = Field(..., alias="total_reservations")
    upcomingReservations: int = Field(..., alias="upcoming_reservations")
    completedReservations: int = Field(..., alias="completed_reservations")
    cancelledReservations: int = Field(..., alias="cancelled_reservations")
    totalSpent: int = Field(..., alias="total_spent")
    favoriteSite: Optional[str] = Field(None, alias="favorite_site")

    class Config:
        populate_by_name = True