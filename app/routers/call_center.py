# app/routers/call_center.py - Router pour le centre d'appels et support client
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File
from typing import Optional, List
from datetime import datetime

from app.schemas.call_center import (
    CallbackRequestCreate,
    CallbackRequestResponse,
    ComplaintCreate,
    ComplaintResponse,
    ComplaintListResponse,
    CallHistoryResponse,
    SupportTicketCreate,
    SupportTicketResponse
)
from app.services.call_center_service import CallCenterService
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/call-center", tags=["Centre d'Appels"])


@router.post("/callback-request", response_model=CallbackRequestResponse, status_code=status.HTTP_201_CREATED)
async def request_callback(
        callback_data: CallbackRequestCreate,
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Demander un rappel téléphonique

    - **phone**: Numéro de téléphone
    - **preferred_time**: Horaire souhaité (optionnel)
    - **subject**: Sujet de l'appel
    - **description**: Description détaillée (optionnel)

    Un conseiller vous rappellera dans les plus brefs délais
    """
    try:
        callback = await call_center_service.create_callback_request(
            user_id=current_user["id"],
            callback_data=callback_data
        )
        return callback
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me/callbacks")
async def get_my_callback_requests(
        status: Optional[str] = Query(None, description="pending, scheduled, completed, cancelled"),
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=50),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer mes demandes de rappel

    Statuts:
    - **pending**: En attente de traitement
    - **scheduled**: Programmé
    - **completed**: Effectué
    - **cancelled**: Annulé
    """
    callbacks = await call_center_service.get_user_callbacks(
        user_id=current_user["id"],
        status_filter=status,
        page=page,
        limit=limit
    )

    return callbacks


@router.put("/callbacks/{callback_id}/cancel")
async def cancel_callback_request(
        callback_id: str,
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Annuler une demande de rappel
    """
    try:
        await call_center_service.cancel_callback(
            callback_id=callback_id,
            user_id=current_user["id"]
        )
        return {"message": "Demande de rappel annulée"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/me/history", response_model=CallHistoryResponse)
async def get_call_history(
        page: int = Query(1, ge=1),
        limit: int = Query(20, ge=1, le=100),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer l'historique de mes appels

    Inclut:
    - Appels entrants et sortants
    - Date et heure
    - Durée
    - Agent concerné
    - Résumé de la conversation
    - Suivi
    """
    history = await call_center_service.get_call_history(
        user_id=current_user["id"],
        page=page,
        limit=limit
    )

    return history


@router.post("/complaints", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
async def create_complaint(
        complaint_data: ComplaintCreate,
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Créer une réclamation

    - **reservation_id**: ID de la réservation concernée (optionnel)
    - **subject**: Sujet de la réclamation
    - **description**: Description détaillée
    - **priority**: low, medium, high
    - **category**: service, quality, payment, other

    Retourne un numéro de ticket unique
    """
    try:
        complaint = await call_center_service.create_complaint(
            user_id=current_user["id"],
            complaint_data=complaint_data
        )
        return complaint
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me/complaints", response_model=ComplaintListResponse)
async def get_my_complaints(
        status: Optional[str] = Query(None, description="open, in_progress, resolved, closed"),
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=50),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer mes réclamations

    Statuts:
    - **open**: Nouvelle réclamation
    - **in_progress**: En cours de traitement
    - **resolved**: Résolue
    - **closed**: Clôturée
    """
    complaints = await call_center_service.get_user_complaints(
        user_id=current_user["id"],
        status_filter=status,
        page=page,
        limit=limit
    )

    return complaints


@router.get("/complaints/{complaint_id}", response_model=ComplaintResponse)
async def get_complaint_details(
        complaint_id: str,
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer les détails d'une réclamation

    Inclut:
    - Informations complètes
    - Historique des échanges
    - Agent assigné
    - Actions entreprises
    - Statut actuel
    """
    complaint = await call_center_service.get_complaint_details(
        complaint_id=complaint_id,
        user_id=current_user["id"]
    )

    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Réclamation non trouvée"
        )

    return complaint


@router.post("/complaints/{complaint_id}/messages")
async def add_complaint_message(
        complaint_id: str,
        message: str = Query(..., min_length=10),
        attachments: Optional[List[UploadFile]] = File(None),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Ajouter un message à une réclamation

    - **message**: Message texte
    - **attachments**: Pièces jointes (images, PDF)
    """
    try:
        result = await call_center_service.add_complaint_message(
            complaint_id=complaint_id,
            user_id=current_user["id"],
            message=message,
            attachments=attachments
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/complaints/{complaint_id}/close")
async def close_complaint(
        complaint_id: str,
        satisfaction_rating: Optional[int] = Query(None, ge=1, le=5),
        feedback: Optional[str] = Query(None),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Clôturer une réclamation

    - **satisfaction_rating**: Note de 1 à 5
    - **feedback**: Commentaire (optionnel)
    """
    try:
        await call_center_service.close_complaint(
            complaint_id=complaint_id,
            user_id=current_user["id"],
            satisfaction_rating=satisfaction_rating,
            feedback=feedback
        )
        return {"message": "Réclamation clôturée"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/support-tickets", response_model=SupportTicketResponse, status_code=status.HTTP_201_CREATED)
async def create_support_ticket(
        ticket_data: SupportTicketCreate,
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Créer un ticket de support

    - **subject**: Sujet
    - **description**: Description du problème
    - **category**: technical, account, booking, payment, other
    - **priority**: low, medium, high, urgent

    Pour les questions générales et problèmes techniques
    """
    try:
        ticket = await call_center_service.create_support_ticket(
            user_id=current_user["id"],
            ticket_data=ticket_data
        )
        return ticket
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me/support-tickets")
async def get_my_support_tickets(
        status: Optional[str] = Query(None, description="open, in_progress, resolved, closed"),
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=50),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer mes tickets de support
    """
    tickets = await call_center_service.get_user_support_tickets(
        user_id=current_user["id"],
        status_filter=status,
        page=page,
        limit=limit
    )

    return tickets


@router.get("/support-tickets/{ticket_id}")
async def get_support_ticket_details(
        ticket_id: str,
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer les détails d'un ticket de support
    """
    ticket = await call_center_service.get_support_ticket_details(
        ticket_id=ticket_id,
        user_id=current_user["id"]
    )

    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket de support non trouvé"
        )

    return ticket


@router.get("/faq")
async def get_faq(
        category: Optional[str] = Query(None, description="Catégorie"),
        search: Optional[str] = Query(None, description="Recherche"),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer la FAQ

    - **category**: Filtrer par catégorie
    - **search**: Rechercher dans la FAQ

    Catégories:
    - Réservations
    - Paiements
    - Fidélité
    - Compte
    - Sites et activités
    """
    faq = await call_center_service.get_faq(
        category=category,
        search_query=search
    )

    return {
        "faq": faq,
        "total": len(faq)
    }


@router.post("/faq/{faq_id}/helpful")
async def mark_faq_helpful(
        faq_id: str,
        helpful: bool = Query(..., description="Cette réponse est-elle utile?"),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Évaluer l'utilité d'une réponse FAQ
    """
    await call_center_service.rate_faq(
        faq_id=faq_id,
        user_id=current_user["id"],
        is_helpful=helpful
    )

    return {"message": "Merci pour votre retour"}


@router.get("/operating-hours")
async def get_operating_hours(
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer les horaires du centre d'appels

    Par jour de la semaine avec:
    - Heures d'ouverture
    - Langues disponibles
    - Numéros de téléphone
    """
    hours = await call_center_service.get_operating_hours()

    return hours


@router.get("/contact-info")
async def get_contact_info(
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer les informations de contact

    - Numéros de téléphone
    - Emails
    - Adresses
    - Réseaux sociaux
    - Horaires
    """
    contact_info = await call_center_service.get_contact_info()

    return contact_info


@router.get("/me/satisfaction")
async def get_satisfaction_surveys(
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Récupérer les enquêtes de satisfaction en attente

    Après une interaction avec le support
    """
    surveys = await call_center_service.get_pending_surveys(
        user_id=current_user["id"]
    )

    return {
        "surveys": surveys,
        "total": len(surveys)
    }


@router.post("/satisfaction/{survey_id}/submit")
async def submit_satisfaction_survey(
        survey_id: str,
        rating: int = Query(..., ge=1, le=5, description="Note de 1 à 5"),
        feedback: Optional[str] = Query(None),
        current_user: dict = Depends(get_current_user),
        call_center_service: CallCenterService = Depends()
):
    """
    Soumettre une enquête de satisfaction

    - **rating**: Note de 1 à 5
    - **feedback**: Commentaire (optionnel)
    """
    try:
        await call_center_service.submit_satisfaction_survey(
            survey_id=survey_id,
            user_id=current_user["id"],
            rating=rating,
            feedback=feedback
        )
        return {"message": "Merci pour votre retour"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )