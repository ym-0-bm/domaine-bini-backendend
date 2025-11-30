# routers/payments.py - Gestion des paiements
"""
app/routers/payments.py
Router pour la gestion des paiements
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status, Request
from fastapi.responses import FileResponse
from typing import Optional

from app.schemas.payment import (
    PaymentInitiate,
    PaymentResponse,
    PaymentListResponse,
    PaymentDetailResponse,
    RefundRequest,
    RefundResponse
)
from app.services.payment_service import PaymentService
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/payments", tags=["Paiements"])


@router.post("/initiate", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def initiate_payment(
        payment_data: PaymentInitiate,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Initier un nouveau paiement

    - **reservation_id**: ID de la réservation
    - **payment_method**: orange_money, mtn_money, moov_money, wave, card
    - **phone**: Numéro de téléphone (pour Mobile Money)
    - **return_url**: URL de retour après paiement (optionnel)

    Retourne:
    - ID du paiement
    - URL de paiement (si applicable)
    - Instructions de paiement
    """
    try:
        payment = await payment_service.initiate_payment(
            user_id=current_user["id"],
            payment_data=payment_data
        )
        return payment
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{payment_id}/status", response_model=PaymentDetailResponse)
async def get_payment_status(
        payment_id: str,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Vérifier le statut d'un paiement

    Statuts possibles:
    - pending: En attente
    - processing: En cours de traitement
    - completed: Complété avec succès
    - failed: Échoué
    - cancelled: Annulé
    - refunded: Remboursé
    """
    payment = await payment_service.get_payment_status(
        payment_id=payment_id,
        user_id=current_user["id"]
    )

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paiement non trouvé"
        )

    return payment


@router.post("/cinetpay/webhook")
async def cinetpay_webhook(
        request: Request,
        payment_service: PaymentService = Depends()
):
    """
    Webhook pour les notifications CinetPay

    Traite les callbacks de:
    - Orange Money
    - MTN Money
    - Moov Money
    - Wave
    """
    try:
        body = await request.json()
        result = await payment_service.handle_cinetpay_webhook(body)
        return {"status": "ok", "message": result}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/stripe/webhook")
async def stripe_webhook(
        request: Request,
        payment_service: PaymentService = Depends()
):
    """
    Webhook pour les notifications Stripe

    Traite les événements de paiement par carte bancaire
    """
    try:
        payload = await request.body()
        sig_header = request.headers.get("stripe-signature")

        result = await payment_service.handle_stripe_webhook(
            payload=payload,
            signature=sig_header
        )
        return {"status": "ok", "message": result}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me/history", response_model=PaymentListResponse)
async def get_payment_history(
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=100),
        status: Optional[str] = Query(None, description="Filtrer par statut"),
        payment_method: Optional[str] = Query(None, description="Filtrer par méthode"),
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Historique de mes paiements

    Filtres:
    - **status**: pending, completed, failed, refunded
    - **payment_method**: orange_money, mtn_money, moov_money, wave, card
    """
    payments = await payment_service.get_user_payment_history(
        user_id=current_user["id"],
        page=page,
        limit=limit,
        status_filter=status,
        method_filter=payment_method
    )

    return payments


@router.get("/{payment_id}/invoice")
async def download_invoice(
        payment_id: str,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Télécharger la facture d'un paiement (PDF)

    Inclut:
    - Détails du paiement
    - Informations de facturation
    - Récapitulatif des services
    - Mentions légales
    """
    try:
        invoice_path = await payment_service.generate_invoice_pdf(
            payment_id=payment_id,
            user_id=current_user["id"]
        )

        return FileResponse(
            path=invoice_path,
            media_type="application/pdf",
            filename=f"facture_{payment_id}.pdf"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/{payment_id}/refund", response_model=RefundResponse)
async def request_refund(
        payment_id: str,
        refund_data: RefundRequest,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Demander un remboursement

    - **reason**: Motif du remboursement
    - **amount**: Montant (optionnel, remboursement partiel possible)

    Le remboursement est soumis à approbation
    """
    try:
        refund = await payment_service.request_refund(
            payment_id=payment_id,
            user_id=current_user["id"],
            refund_data=refund_data
        )
        return refund
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{payment_id}/refund/status")
async def get_refund_status(
        payment_id: str,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Vérifier le statut d'une demande de remboursement

    Statuts:
    - pending: En attente de traitement
    - approved: Approuvé
    - processing: En cours
    - completed: Remboursé
    - rejected: Refusé
    """
    refund_status = await payment_service.get_refund_status(
        payment_id=payment_id,
        user_id=current_user["id"]
    )

    if not refund_status:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Aucune demande de remboursement trouvée"
        )

    return refund_status


@router.get("/methods")
async def get_payment_methods(
        payment_service: PaymentService = Depends()
):
    """
    Récupérer les méthodes de paiement disponibles

    Retourne:
    - Mobile Money (Orange, MTN, Moov, Wave)
    - Cartes bancaires (Visa, Mastercard)
    - Disponibilité par pays
    - Frais de transaction
    """
    methods = await payment_service.get_available_payment_methods()
    return {
        "payment_methods": methods
    }


@router.get("/statistics/me")
async def get_payment_statistics(
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Statistiques de mes paiements

    Retourne:
    - Total dépensé
    - Nombre de transactions
    - Méthode de paiement préférée
    - Historique mensuel
    """
    stats = await payment_service.get_user_payment_statistics(
        user_id=current_user["id"]
    )

    return stats


@router.post("/{payment_id}/retry")
async def retry_payment(
        payment_id: str,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Réessayer un paiement échoué

    Génère une nouvelle tentative de paiement avec les mêmes détails
    """
    try:
        payment = await payment_service.retry_failed_payment(
            payment_id=payment_id,
            user_id=current_user["id"]
        )
        return payment
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{payment_id}/receipt")
async def download_receipt(
        payment_id: str,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Télécharger le reçu de paiement

    Version simplifiée de la facture pour preuve de paiement
    """
    try:
        receipt_path = await payment_service.generate_receipt_pdf(
            payment_id=payment_id,
            user_id=current_user["id"]
        )

        return FileResponse(
            path=receipt_path,
            media_type="application/pdf",
            filename=f"recu_{payment_id}.pdf"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/save-method")
async def save_payment_method(
        method_data: dict,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Enregistrer une méthode de paiement pour utilisation future

    - **type**: card ou mobile_money
    - **details**: Informations de la méthode (tokenisées)
    """
    try:
        saved_method = await payment_service.save_payment_method(
            user_id=current_user["id"],
            method_data=method_data
        )
        return saved_method
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/saved-methods")
async def get_saved_payment_methods(
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Récupérer mes méthodes de paiement enregistrées

    Retourne uniquement des tokens sécurisés, jamais les informations complètes
    """
    methods = await payment_service.get_saved_payment_methods(
        user_id=current_user["id"]
    )

    return {
        "saved_methods": methods,
        "total": len(methods)
    }


@router.delete("/saved-methods/{method_id}")
async def delete_saved_payment_method(
        method_id: str,
        current_user: dict = Depends(get_current_user),
        payment_service: PaymentService = Depends()
):
    """
    Supprimer une méthode de paiement enregistrée
    """
    try:
        await payment_service.delete_saved_payment_method(
            method_id=method_id,
            user_id=current_user["id"]
        )
        return {"message": "Méthode de paiement supprimée avec succès"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )