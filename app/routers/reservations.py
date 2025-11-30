# routers/reservations.py - Gestion des réservations
"""
app/routers/reservations.py
Router pour les réservations avec support du format frontend
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status, Response
from fastapi.responses import FileResponse
from typing import Optional, List
from datetime import date, datetime

from app.schemas.reservation import (
    # Nouveaux schémas pour le frontend
    FrontendReservationRequest,
    FrontendReservationResponse,
    ProcessedReservationData,
    # Schémas classiques
    ReservationCreate,
    ReservationUpdate,
    ReservationResponse,
    ReservationListResponse,
    ReservationDetailResponse,
    QRCodeVerification,
    QRCodeVerificationResponse,
    CancellationResponse,
    ModificationEligibility,
    CancellationEligibility,
    ReservationStatistics
)
from app.services.reservation_service import ReservationService
from app.core.dependencies import get_current_user, get_current_user_optional

router = APIRouter(prefix="/reservations", tags=["Réservations"])


# ============================================
# NOUVEAU ENDPOINT POUR LE FRONTEND
# ============================================

@router.post("/frontend", response_model=FrontendReservationResponse, status_code=status.HTTP_201_CREATED)
async def create_reservation_from_frontend(
        reservation_data: FrontendReservationRequest,
        reservation_service: ReservationService = Depends()
):
    """
    🆕 Endpoint spécial pour accepter les réservations depuis le frontend

    Accepte le format JSON exact envoyé par le frontend et le transforme
    pour le système interne.

    **Format attendu:**
    ```json
    {
      "reference": "BINI-6L92K1X9Q2",
      "timestamp": "2025-02-15T14:32:45.123Z",
      "site": {
        "id": 1,
        "name": "Bini Forêt",
        "region": "Grand-Bassam",
        "price": 50000
      },
      "visitor": {
        "name": "Jean Dupont",
        "email": "jean@example.com",
        "phone": "+225 07 12 34 56 78",
        "country": "Côte d'Ivoire",
        "city": "Abidjan"
      },
      "booking": {
        "date": "2025-03-10",
        "time": "14:00",
        "guestCount": 4,
        "activities": [
          { "id": 1, "name": "Tyrolienne", "duration": "30 min" },
          { "id": 2, "name": "Baignade", "duration": "45 min" }
        ],
        "totalPrice": 200000
      },
      "payment": {
        "method": "mobile",
        "provider": "Wave",
        "status": "completed"
      }
    }
    ```

    **Réponse:**
    Retourne les détails de la réservation créée avec QR code
    """
    try:
        # Transformer et créer la réservation
        result = await reservation_service.create_reservation_from_frontend(
            reservation_data
        )

        return FrontendReservationResponse(
            success=True,
            message="Réservation créée avec succès",
            data=result
        )

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de la création de la réservation: {str(e)}"
        )


@router.get("/reference/{external_reference}")
async def get_reservation_by_external_reference(
        external_reference: str,
        reservation_service: ReservationService = Depends()
):
    """
    Récupérer une réservation par sa référence externe (ex: BINI-6L92K1X9Q2)

    Utile pour que le frontend puisse retrouver une réservation
    """
    try:
        reservation = await reservation_service.get_by_external_reference(
            external_reference
        )

        if not reservation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Réservation non trouvée"
            )

        return {
            "success": True,
            "data": reservation
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================
# ENDPOINTS CLASSIQUES (CONSERVÉS)
# ============================================

@router.post("", response_model=ReservationResponse, status_code=status.HTTP_201_CREATED)
async def create_reservation(
        reservation_data: ReservationCreate,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Créer une nouvelle réservation (méthode classique avec authentification)

    Utilisé pour les réservations depuis l'application mobile ou
    l'espace client authentifié.
    """
    try:
        reservation = await reservation_service.create_reservation(
            user_id=current_user["id"],
            reservation_data=reservation_data
        )
        return reservation
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me", response_model=ReservationListResponse)
async def get_my_reservations(
        status: Optional[str] = Query(None, description="Statut: pending, confirmed, completed, cancelled"),
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=100),
        sort: str = Query("date", description="Tri: date, created_at, status"),
        order: str = Query("desc", description="Ordre: asc, desc"),
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Récupérer mes réservations
    """
    reservations = await reservation_service.get_user_reservations(
        user_id=current_user["id"],
        status_filter=status,
        page=page,
        limit=limit,
        sort_by=sort,
        order_by=order
    )

    return reservations


@router.get("/me/upcoming")
async def get_upcoming_reservations(
        limit: int = Query(5, ge=1, le=20),
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Récupérer mes prochaines réservations
    """
    reservations = await reservation_service.get_upcoming_reservations(
        user_id=current_user["id"],
        limit=limit
    )

    return {
        "reservations": reservations,
        "total": len(reservations)
    }


@router.get("/{reservation_id}", response_model=ReservationDetailResponse)
async def get_reservation_details(
        reservation_id: str,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Récupérer les détails d'une réservation
    """
    reservation = await reservation_service.get_reservation_by_id(
        reservation_id=reservation_id,
        user_id=current_user["id"]
    )

    if not reservation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Réservation non trouvée"
        )

    return reservation


@router.put("/{reservation_id}", response_model=ReservationResponse)
async def update_reservation(
        reservation_id: str,
        update_data: ReservationUpdate,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Modifier une réservation existante
    """
    try:
        reservation = await reservation_service.update_reservation(
            reservation_id=reservation_id,
            user_id=current_user["id"],
            update_data=update_data
        )
        return reservation
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{reservation_id}")
async def cancel_reservation(
        reservation_id: str,
        reason: Optional[str] = Query(None, description="Raison de l'annulation"),
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Annuler une réservation
    """
    try:
        result = await reservation_service.cancel_reservation(
            reservation_id=reservation_id,
            user_id=current_user["id"],
            cancellation_reason=reason
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/verify-qr", response_model=QRCodeVerificationResponse)
async def verify_qr_code(
        qr_data: QRCodeVerification,
        reservation_service: ReservationService = Depends()
):
    """
    Vérifier la validité d'un QR code
    """
    try:
        result = await reservation_service.verify_qr_code(qr_data.qrCode)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{reservation_id}/ticket")
async def download_ticket(
        reservation_id: str,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Télécharger le billet de réservation (PDF)
    """
    try:
        ticket_path = await reservation_service.generate_ticket_pdf(
            reservation_id=reservation_id,
            user_id=current_user["id"]
        )

        return FileResponse(
            path=ticket_path,
            media_type="application/pdf",
            filename=f"billet_{reservation_id}.pdf"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/{reservation_id}/check-in")
async def check_in_reservation(
        reservation_id: str,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Enregistrer l'arrivée sur le site (check-in)
    """
    try:
        result = await reservation_service.check_in(
            reservation_id=reservation_id,
            user_id=current_user["id"]
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{reservation_id}/can-modify")
async def can_modify_reservation(
        reservation_id: str,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Vérifier si une réservation peut être modifiée
    """
    result = await reservation_service.check_modification_eligibility(
        reservation_id=reservation_id,
        user_id=current_user["id"]
    )

    return result


@router.get("/{reservation_id}/can-cancel")
async def can_cancel_reservation(
        reservation_id: str,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Vérifier si une réservation peut être annulée
    """
    result = await reservation_service.check_cancellation_eligibility(
        reservation_id=reservation_id,
        user_id=current_user["id"]
    )

    return result


@router.post("/{reservation_id}/resend-confirmation")
async def resend_confirmation(
        reservation_id: str,
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Renvoyer l'email de confirmation
    """
    try:
        await reservation_service.resend_confirmation(
            reservation_id=reservation_id,
            user_id=current_user["id"]
        )
        return {"message": "Confirmation renvoyée avec succès"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/statistics/me")
async def get_my_reservation_stats(
        current_user: dict = Depends(get_current_user),
        reservation_service: ReservationService = Depends()
):
    """
    Statistiques de mes réservations
    """
    stats = await reservation_service.get_user_reservation_stats(
        user_id=current_user["id"]
    )

    return stats