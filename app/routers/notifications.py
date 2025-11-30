# routers/notifications.py - Notifications
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional, List

from app.schemas.notification import (
    NotificationResponse,
    NotificationListResponse,
    NotificationPreferences,
    PushSubscription
)
from app.services.notification_service import NotificationService
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/me", response_model=NotificationListResponse)
async def get_my_notifications(
        page: int = Query(1, ge=1),
        limit: int = Query(20, ge=1, le=100),
        unread: Optional[bool] = Query(None, description="Filtrer par non lues"),
        type: Optional[str] = Query(None, description="Type de notification"),
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Récupérer mes notifications

    Filtres:
    - **unread**: true/false pour les notifications non lues
    - **type**: reservation, payment, promotion, system, loyalty, etc.

    Types de notifications:
    - **reservation**: Confirmations, rappels, modifications
    - **payment**: Paiements, remboursements
    - **promotion**: Offres spéciales, réductions
    - **loyalty**: Points, badges, récompenses
    - **system**: Mises à jour, maintenance
    - **social**: Avis, commentaires
    """
    notifications = await notification_service.get_user_notifications(
        user_id=current_user["id"],
        page=page,
        limit=limit,
        unread_only=unread,
        notification_type=type
    )

    return notifications


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification_details(
        notification_id: str,
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Récupérer les détails d'une notification
    """
    notification = await notification_service.get_notification_by_id(
        notification_id=notification_id,
        user_id=current_user["id"]
    )

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification non trouvée"
        )

    return notification


@router.put("/{notification_id}/read")
async def mark_notification_as_read(
        notification_id: str,
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Marquer une notification comme lue
    """
    try:
        await notification_service.mark_as_read(
            notification_id=notification_id,
            user_id=current_user["id"]
        )
        return {"message": "Notification marquée comme lue"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.put("/mark-all-read")
async def mark_all_notifications_as_read(
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Marquer toutes les notifications comme lues
    """
    count = await notification_service.mark_all_as_read(
        user_id=current_user["id"]
    )

    return {
        "message": f"{count} notification(s) marquée(s) comme lue(s)",
        "count": count
    }


@router.delete("/{notification_id}")
async def delete_notification(
        notification_id: str,
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Supprimer une notification
    """
    try:
        await notification_service.delete_notification(
            notification_id=notification_id,
            user_id=current_user["id"]
        )
        return {"message": "Notification supprimée"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/clear-all")
async def clear_all_notifications(
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Supprimer toutes les notifications
    """
    count = await notification_service.clear_all_notifications(
        user_id=current_user["id"]
    )

    return {
        "message": f"{count} notification(s) supprimée(s)",
        "count": count
    }


@router.get("/preferences", response_model=NotificationPreferences)
async def get_notification_preferences(
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Récupérer mes préférences de notification

    Inclut:
    - Activation par canal (email, SMS, push)
    - Activation par type de notification
    - Horaires de notification
    - Fréquence (temps réel, résumé quotidien, hebdomadaire)
    """
    preferences = await notification_service.get_preferences(
        user_id=current_user["id"]
    )

    return preferences


@router.put("/preferences", response_model=NotificationPreferences)
async def update_notification_preferences(
        preferences: NotificationPreferences,
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Mettre à jour mes préférences de notification

    Configurable par canal et par type:
    - **email**: Activer/désactiver les emails
    - **sms**: Activer/désactiver les SMS
    - **push**: Activer/désactiver les notifications push
    - **categories**: Choix par type de notification
    - **quiet_hours**: Définir des heures de silence
    - **frequency**: Temps réel ou résumés
    """
    try:
        updated_preferences = await notification_service.update_preferences(
            user_id=current_user["id"],
            preferences=preferences
        )
        return updated_preferences
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/push/subscribe", status_code=status.HTTP_201_CREATED)
async def subscribe_push_notifications(
        subscription: PushSubscription,
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    S'abonner aux notifications push

    Enregistre l'endpoint pour les notifications web push
    """
    try:
        await notification_service.subscribe_push(
            user_id=current_user["id"],
            subscription_data=subscription
        )
        return {"message": "Abonnement aux notifications push réussi"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/push/unsubscribe")
async def unsubscribe_push_notifications(
        endpoint: str = Query(..., description="Endpoint de la souscription"),
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Se désabonner des notifications push
    """
    try:
        await notification_service.unsubscribe_push(
            user_id=current_user["id"],
            endpoint=endpoint
        )
        return {"message": "Désabonnement réussi"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/unread-count")
async def get_unread_count(
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Récupérer le nombre de notifications non lues

    Retourne également le nombre par type
    """
    counts = await notification_service.get_unread_counts(
        user_id=current_user["id"]
    )

    return counts


@router.post("/test")
async def send_test_notification(
        type: str = Query(..., description="Type de notification à tester"),
        channel: str = Query(..., description="email, sms, push"),
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Envoyer une notification de test

    Permet de tester la configuration des notifications
    """
    try:
        await notification_service.send_test_notification(
            user_id=current_user["id"],
            notification_type=type,
            channel=channel
        )
        return {"message": f"Notification de test envoyée via {channel}"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/history")
async def get_notification_history(
        days: int = Query(30, ge=1, le=90, description="Nombre de jours"),
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Récupérer l'historique des notifications

    - **days**: Nombre de jours à inclure (max 90)

    Statistiques:
    - Notifications reçues par jour
    - Types les plus fréquents
    - Taux d'ouverture
    """
    history = await notification_service.get_notification_history(
        user_id=current_user["id"],
        days=days
    )

    return history


@router.post("/snooze/{notification_id}")
async def snooze_notification(
        notification_id: str,
        minutes: int = Query(60, ge=15, le=1440, description="Durée en minutes"),
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Reporter une notification

    - **minutes**: Durée avant rappel (15-1440 minutes)

    La notification sera renvoyée après le délai
    """
    try:
        await notification_service.snooze_notification(
            notification_id=notification_id,
            user_id=current_user["id"],
            snooze_minutes=minutes
        )
        return {
            "message": f"Notification reportée de {minutes} minutes"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/scheduled")
async def get_scheduled_notifications(
        current_user: dict = Depends(get_current_user),
        notification_service: NotificationService = Depends()
):
    """
    Récupérer les notifications programmées

    Liste des notifications futures:
    - Rappels de réservation
    - Notifications reportées
    - Alertes planifiées
    """
    scheduled = await notification_service.get_scheduled_notifications(
        user_id=current_user["id"]
    )

    return {
        "scheduled_notifications": scheduled,
        "total": len(scheduled)
    }


@router.get("/types")
async def get_notification_types(
        notification_service: NotificationService = Depends()
):
    """
    Récupérer tous les types de notifications disponibles

    Avec description et possibilité d'activation/désactivation
    """
    types = await notification_service.get_notification_types()

    return {
        "notification_types": types,
        "total": len(types)
    }