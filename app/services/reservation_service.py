"""
app/services/reservation_service.py
Service pour la gestion des réservations
"""

from typing import List, Optional
from datetime import datetime, timedelta
import qrcode
import io
import base64
import secrets

from app.core.database import get_db
from app.core.exceptions import (
    ReservationException,
    ValidationException,
    NotFoundException
)
from app.schemas.reservation import (
    ReservationCreate,
    ReservationUpdate,
    ReservationResponse
)
from app.config import settings


class ReservationService:
    """Service de gestion des réservations"""

    def __init__(self):
        self.db = get_db()

    async def create_reservation(
            self,
            user_id: str,
            reservation_data: ReservationCreate
    ) -> ReservationResponse:
        """
        Créer une nouvelle réservation
        """
        # Vérifier la disponibilité
        slot = await self.db.slot.find_unique(
            where={"id": reservation_data.slotId}
        )

        if not slot:
            raise NotFoundException(message="Créneau non trouvé")

        if slot.bookedSlots + reservation_data.guests > slot.capacity:
            raise ReservationException(
                message="Capacité insuffisante",
                details={
                    "available": slot.capacity - slot.bookedSlots,
                    "requested": reservation_data.guests
                }
            )

        # Calculer le montant total
        site = await self.db.site.find_unique(
            where={"id": reservation_data.siteId}
        )
        total_amount = site.basePrice * reservation_data.guests

        # Ajouter le coût des activités
        if reservation_data.activities:
            activities = await self.db.activity.find_many(
                where={"id": {"in": reservation_data.activities}}
            )
            for activity in activities:
                total_amount += activity.price * reservation_data.guests

        # Générer un numéro de réservation unique
        reservation_number = self._generate_reservation_number()

        # Générer le QR code
        qr_code = self._generate_qr_code(reservation_number)

        # Créer la réservation
        reservation = await self.db.reservation.create(
            data={
                "userId": user_id,
                "siteId": reservation_data.siteId,
                "slotId": reservation_data.slotId,
                "reservationNumber": reservation_number,
                "visitDate": datetime.combine(
                    reservation_data.date,
                    datetime.min.time()
                ),
                "guests": reservation_data.guests,
                "activities": reservation_data.activities,
                "totalAmount": total_amount,
                "specialRequests": reservation_data.specialRequests,
                "qrCode": qr_code,
                "status": "PENDING"
            }
        )

        # Mettre à jour le nombre de places réservées
        await self.db.slot.update(
            where={"id": slot.id},
            data={"bookedSlots": slot.bookedSlots + reservation_data.guests}
        )

        # Envoyer une notification
        await self._send_reservation_notification(reservation.id)

        return ReservationResponse.model_validate(reservation)

    async def get_user_reservations(
            self,
            user_id: str,
            status_filter: Optional[str] = None,
            page: int = 1,
            limit: int = 10,
            sort_by: str = "date",
            order_by: str = "desc"
    ):
        """
        Récupérer les réservations d'un utilisateur
        """
        where_clause = {"userId": user_id}

        if status_filter:
            where_clause["status"] = status_filter

        # Calculer le skip
        skip = (page - 1) * limit

        # Récupérer les réservations
        reservations = await self.db.reservation.find_many(
            where=where_clause,
            skip=skip,
            take=limit,
            order_by={sort_by: order_by}
        )

        # Compter le total
        total = await self.db.reservation.count(where=where_clause)

        return {
            "reservations": reservations,
            "total": total,
            "page": page,
            "limit": limit
        }

    async def get_reservation_by_id(
            self,
            reservation_id: str,
            user_id: str
    ):
        """
        Récupérer une réservation par ID
        """
        reservation = await self.db.reservation.find_unique(
            where={"id": reservation_id},
            include={
                "site": True,
                "slot": True,
                "payment": True
            }
        )

        if not reservation:
            raise NotFoundException(message="Réservation non trouvée")

        if reservation.userId != user_id:
            raise ValidationException(
                message="Vous n'avez pas accès à cette réservation"
            )

        return reservation

    async def update_reservation(
            self,
            reservation_id: str,
            user_id: str,
            update_data: ReservationUpdate
    ):
        """
        Modifier une réservation
        """
        reservation = await self.get_reservation_by_id(reservation_id, user_id)

        # Vérifier si la modification est autorisée
        if reservation.status not in ["PENDING", "CONFIRMED"]:
            raise ReservationException(
                message="Cette réservation ne peut plus être modifiée"
            )

        # Vérifier le délai de modification
        hours_until_visit = (
                                    reservation.visitDate - datetime.utcnow()
                            ).total_seconds() / 3600

        if hours_until_visit < settings.FREE_CANCELLATION_HOURS:
            raise ReservationException(
                message="Délai de modification dépassé"
            )

        # Mettre à jour la réservation
        update_dict = update_data.model_dump(exclude_unset=True)

        updated_reservation = await self.db.reservation.update(
            where={"id": reservation_id},
            data=update_dict
        )

        return updated_reservation

    async def cancel_reservation(
            self,
            reservation_id: str,
            user_id: str,
            cancellation_reason: Optional[str] = None
    ):
        """
        Annuler une réservation
        """
        reservation = await self.get_reservation_by_id(reservation_id, user_id)

        if reservation.status == "CANCELLED":
            raise ReservationException(
                message="Cette réservation est déjà annulée"
            )

        # Calculer le remboursement
        refund_info = await self._calculate_refund(reservation)

        # Annuler la réservation
        await self.db.reservation.update(
            where={"id": reservation_id},
            data={
                "status": "CANCELLED",
                "cancellationReason": cancellation_reason,
                "cancelledAt": datetime.utcnow()
            }
        )

        # Libérer les places
        slot = await self.db.slot.find_unique(
            where={"id": reservation.slotId}
        )
        await self.db.slot.update(
            where={"id": slot.id},
            data={"bookedSlots": slot.bookedSlots - reservation.guests}
        )

        # Traiter le remboursement
        await self._process_refund(reservation.id, refund_info)

        return refund_info

    async def verify_qr_code(self, qr_code: str):
        """
        Vérifier un QR code
        """
        reservation = await self.db.reservation.find_first(
            where={"qrCode": qr_code},
            include={"site": True, "user": True}
        )

        if not reservation:
            return {
                "valid": False,
                "message": "QR code invalide"
            }

        # Vérifier le statut
        if reservation.status != "CONFIRMED":
            return {
                "valid": False,
                "message": f"Réservation {reservation.status}"
            }

        # Vérifier la date
        if reservation.visitDate.date() != datetime.now().date():
            return {
                "valid": False,
                "message": "Cette réservation n'est pas pour aujourd'hui"
            }

        return {
            "valid": True,
            "reservation": reservation,
            "message": "QR code valide"
        }

    # Méthodes privées

    def _generate_reservation_number(self) -> str:
        """Générer un numéro de réservation unique"""
        prefix = "DB"
        timestamp = datetime.now().strftime("%Y%m%d")
        random_part = secrets.token_hex(4).upper()
        return f"{prefix}{timestamp}{random_part}"

    def _generate_qr_code(self, data: str) -> str:
        """Générer un QR code"""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Convertir en base64
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        img_str = base64.b64encode(buffer.getvalue()).decode()

        return f"data:image/png;base64,{img_str}"

    async def _calculate_refund(self, reservation) -> dict:
        """Calculer le montant du remboursement"""
        hours_until_visit = (
                                    reservation.visitDate - datetime.utcnow()
                            ).total_seconds() / 3600

        if hours_until_visit >= settings.FREE_CANCELLATION_HOURS:
            # Remboursement complet
            return {
                "message": "Réservation annulée",
                "refund_amount": reservation.totalAmount,
                "cancellation_fee": 0,
                "refund_status": "processing"
            }
        elif hours_until_visit >= settings.PARTIAL_REFUND_HOURS:
            # Remboursement partiel
            cancellation_fee = int(
                reservation.totalAmount *
                settings.CANCELLATION_FEE_PERCENTAGE / 100
            )
            refund_amount = reservation.totalAmount - cancellation_fee
            return {
                "message": "Réservation annulée avec frais",
                "refund_amount": refund_amount,
                "cancellation_fee": cancellation_fee,
                "refund_status": "processing"
            }
        else:
            # Pas de remboursement
            return {
                "message": "Réservation annulée sans remboursement",
                "refund_amount": 0,
                "cancellation_fee": reservation.totalAmount,
                "refund_status": "none"
            }

    async def _process_refund(self, reservation_id: str, refund_info: dict):
        """Traiter le remboursement"""
        # TODO: Implémenter la logique de remboursement avec CinetPay/Stripe
        pass

    async def _send_reservation_notification(self, reservation_id: str):
        """Envoyer une notification de réservation"""
        # TODO: Implémenter l'envoi de notifications
        pass