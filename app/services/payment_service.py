"""
app/services/payment_service.py
Service pour la gestion des paiements
"""

import stripe
import requests
from typing import Dict

from app.core.database import get_db
from app.core.exceptions import PaymentException
from app.schemas.payment import PaymentInitiate
from app.config import settings


class PaymentService:
    """Service de gestion des paiements"""

    def __init__(self):
        self.db = get_db()
        stripe.api_key = settings.STRIPE_SECRET_KEY

    async def initiate_payment(
            self,
            user_id: str,
            payment_data: PaymentInitiate
    ):
        """
        Initier un paiement
        """
        # Récupérer la réservation
        reservation = await self.db.reservation.find_unique(
            where={"id": payment_data.reservationId}
        )

        if not reservation:
            raise PaymentException(message="Réservation non trouvée")

        if reservation.userId != user_id:
            raise PaymentException(
                message="Vous n'avez pas accès à cette réservation"
            )

        # Vérifier si un paiement existe déjà
        existing_payment = await self.db.payment.find_first(
            where={
                "reservationId": reservation.id,
                "status": {"in": ["PENDING", "PROCESSING", "COMPLETED"]}
            }
        )

        if existing_payment:
            raise PaymentException(
                message="Un paiement est déjà en cours ou complété"
            )

        # Créer le paiement selon la méthode
        if payment_data.paymentMethod in [
            "ORANGE_MONEY", "MTN_MONEY", "MOOV_MONEY", "WAVE"
        ]:
            return await self._initiate_cinetpay_payment(
                user_id,
                reservation,
                payment_data
            )
        else:
            return await self._initiate_stripe_payment(
                user_id,
                reservation,
                payment_data
            )

    async def _initiate_cinetpay_payment(
            self,
            user_id: str,
            reservation,
            payment_data: PaymentInitiate
    ):
        """Initier un paiement CinetPay"""
        # Créer le paiement dans la BDD
        payment = await self.db.payment.create(
            data={
                "userId": user_id,
                "reservationId": reservation.id,
                "amount": reservation.totalAmount,
                "paymentMethod": payment_data.paymentMethod,
                "provider": "CINETPAY",
                "status": "PENDING"
            }
        )

        # Appeler l'API CinetPay
        cinetpay_data = {
            "apikey": settings.CINETPAY_API_KEY,
            "site_id": settings.CINETPAY_SITE_ID,
            "transaction_id": payment.id,
            "amount": reservation.totalAmount,
            "currency": "XOF",
            "customer_name": f"{reservation.user.firstName} {reservation.user.lastName}",
            "customer_phone": payment_data.phone,
            "description": f"Réservation {reservation.reservationNumber}",
            "notify_url": settings.CINETPAY_NOTIFY_URL,
            "return_url": payment_data.returnUrl or settings.FRONTEND_URL
        }

        try:
            response = requests.post(
                f"{settings.CINETPAY_BASE_URL}/payment",
                json=cinetpay_data,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()

            return {
                "payment_id": payment.id,
                "status": "PENDING",
                "payment_url": result.get("data", {}).get("payment_url"),
                "amount": reservation.totalAmount,
                "currency": "XOF",
                "payment_method": payment_data.paymentMethod,
                "instructions": "Suivez le lien pour effectuer le paiement"
            }
        except Exception as e:
            # Mettre à jour le statut du paiement
            await self.db.payment.update(
                where={"id": payment.id},
                data={"status": "FAILED"}
            )
            raise PaymentException(
                message="Erreur lors de l'initiation du paiement",
                details={"error": str(e)}
            )

    async def _initiate_stripe_payment(
            self,
            user_id: str,
            reservation,
            payment_data: PaymentInitiate
    ):
        """Initier un paiement Stripe"""
        # Créer le paiement dans la BDD
        payment = await self.db.payment.create(
            data={
                "userId": user_id,
                "reservationId": reservation.id,
                "amount": reservation.totalAmount,
                "paymentMethod": payment_data.paymentMethod,
                "provider": "STRIPE",
                "status": "PENDING"
            }
        )

        try:
            # Créer une session de paiement Stripe
            session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[{
                    "price_data": {
                        "currency": "xof",
                        "product_data": {
                            "name": f"Réservation {reservation.reservationNumber}",
                            "description": f"Visite à {reservation.site.name}"
                        },
                        "unit_amount": reservation.totalAmount,
                    },
                    "quantity": 1,
                }],
                mode="payment",
                success_url=f"{settings.FRONTEND_URL}/payment/success?session_id={{CHECKOUT_SESSION_ID}}",
                cancel_url=f"{settings.FRONTEND_URL}/payment/cancel",
                client_reference_id=payment.id,
                metadata={
                    "payment_id": payment.id,
                    "reservation_id": reservation.id
                }
            )

            return {
                "payment_id": payment.id,
                "status": "PENDING",
                "payment_url": session.url,
                "amount": reservation.totalAmount,
                "currency": "XOF",
                "payment_method": payment_data.paymentMethod,
                "instructions": "Suivez le lien pour effectuer le paiement"
            }
        except Exception as e:
            await self.db.payment.update(
                where={"id": payment.id},
                data={"status": "FAILED"}
            )
            raise PaymentException(
                message="Erreur lors de l'initiation du paiement",
                details={"error": str(e)}
            )

    async def handle_cinetpay_webhook(self, webhook_data: Dict):
        """Gérer le webhook CinetPay"""
        transaction_id = webhook_data.get("cpm_trans_id")
        status = webhook_data.get("cpm_result")

        payment = await self.db.payment.find_unique(
            where={"id": transaction_id}
        )

        if not payment:
            return "Payment not found"

        if status == "00":  # Succès
            await self._complete_payment(payment.id, webhook_data)
        else:
            await self.db.payment.update(
                where={"id": payment.id},
                data={"status": "FAILED", "providerResponse": webhook_data}
            )

        return "Webhook processed"

    async def handle_stripe_webhook(self, payload: bytes, signature: str):
        """Gérer le webhook Stripe"""
        try:
            event = stripe.Webhook.construct_event(
                payload,
                signature,
                settings.STRIPE_WEBHOOK_SECRET
            )
        except Exception as e:
            raise PaymentException(
                message="Erreur de vérification du webhook",
                details={"error": str(e)}
            )

        if event["type"] == "checkout.session.completed":
            session = event["data"]["object"]
            payment_id = session["client_reference_id"]

            await self._complete_payment(payment_id, session)

        return "Webhook processed"

    async def _complete_payment(self, payment_id: str, provider_response: Dict):
        """Compléter un paiement"""
        payment = await self.db.payment.update(
            where={"id": payment_id},
            data={
                "status": "COMPLETED",
                "paidAt": datetime.utcnow(),
                "providerResponse": provider_response,
                "transactionId": provider_response.get("id") or provider_response.get("cpm_trans_id")
            }
        )

        # Mettre à jour le statut de la réservation
        await self.db.reservation.update(
            where={"id": payment.reservationId},
            data={"status": "CONFIRMED"}
        )

        # Ajouter des points de fidélité
        await self._add_loyalty_points(payment.userId, payment.reservationId)

        # Envoyer une notification
        await self._send_payment_confirmation(payment.id)

    async def _add_loyalty_points(self, user_id: str, reservation_id: str):
        """Ajouter des points de fidélité"""
        loyalty_profile = await self.db.loyaltyprofile.find_unique(
            where={"userId": user_id}
        )

        if loyalty_profile:
            points = settings.POINTS_PER_VISIT

            await self.db.loyaltyprofile.update(
                where={"id": loyalty_profile.id},
                data={
                    "points": loyalty_profile.points + points,
                    "lifetimePoints": loyalty_profile.lifetimePoints + points
                }
            )

            # Enregistrer la transaction
            await self.db.loyaltytransaction.create(
                data={
                    "loyaltyProfileId": loyalty_profile.id,
                    "points": points,
                    "type": "EARNED",
                    "description": f"Points gagnés pour la réservation",
                    "source": f"reservation:{reservation_id}"
                }
            )

    async def _send_payment_confirmation(self, payment_id: str):
        """Envoyer une confirmation de paiement"""
        # TODO: Implémenter l'envoi de notifications
        pass