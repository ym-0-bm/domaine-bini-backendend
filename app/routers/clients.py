# routers/clients.py - Gestion des clients et CRM
from fastapi import APIRouter, Depends, HTTPException, Query, status, UploadFile, File
from typing import Optional

from app.schemas.client import (
    ClientProfileResponse,
    ClientProfileUpdate,
    ClientPreferences,
    VisitHistoryResponse,
    ClientStatistics
)
from app.services.client_service import ClientService
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/clients", tags=["Clients/CRM"])


@router.get("/me", response_model=ClientProfileResponse)
async def get_my_profile(
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Récupérer mon profil complet

    Inclut:
    - Informations personnelles
    - Niveau de fidélité
    - Statistiques de visite
    - Préférences
    """
    profile = await client_service.get_client_profile(
        user_id=current_user["id"]
    )

    return profile


@router.put("/me", response_model=ClientProfileResponse)
async def update_my_profile(
        profile_data: ClientProfileUpdate,
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Mettre à jour mon profil

    Modifiable:
    - Nom, prénom
    - Téléphone
    - Adresse
    - Date de naissance
    - Photo de profil
    """
    try:
        profile = await client_service.update_client_profile(
            user_id=current_user["id"],
            profile_data=profile_data
        )
        return profile
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/me/avatar", status_code=status.HTTP_200_OK)
async def upload_avatar(
        file: UploadFile = File(...),
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Uploader une photo de profil

    Formats acceptés: JPEG, PNG
    Taille maximale: 5MB
    """
    # Validation du fichier
    if file.content_type not in ["image/jpeg", "image/png"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Format de fichier non supporté. Utilisez JPEG ou PNG."
        )

    try:
        avatar_url = await client_service.upload_avatar(
            user_id=current_user["id"],
            file=file
        )
        return {
            "message": "Photo de profil mise à jour",
            "avatar_url": avatar_url
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me/visits", response_model=VisitHistoryResponse)
async def get_my_visit_history(
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=100),
        site_id: Optional[str] = Query(None, description="Filtrer par site"),
        year: Optional[int] = Query(None, ge=2020, description="Filtrer par année"),
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Récupérer mon historique de visites

    Filtres:
    - **site_id**: Visites d'un site spécifique
    - **year**: Visites d'une année

    Inclut pour chaque visite:
    - Site visité
    - Date et durée
    - Activités réalisées
    - Dépenses
    - Photos/souvenirs
    """
    history = await client_service.get_visit_history(
        user_id=current_user["id"],
        page=page,
        limit=limit,
        site_id=site_id,
        year=year
    )

    return history


@router.get("/me/preferences", response_model=ClientPreferences)
async def get_my_preferences(
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Récupérer mes préférences

    Inclut:
    - Sites favoris
    - Activités préférées
    - Paramètres de notification
    - Langue préférée
    - Préférences de communication
    """
    preferences = await client_service.get_client_preferences(
        user_id=current_user["id"]
    )

    return preferences


@router.put("/me/preferences", response_model=ClientPreferences)
async def update_my_preferences(
        preferences: ClientPreferences,
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Mettre à jour mes préférences

    - **favorite_sites**: Liste des sites favoris
    - **favorite_activities**: Liste des activités préférées
    - **notification_settings**: Préférences de notification
    - **language**: Langue (fr, en, es)
    - **communication_preferences**: Email, SMS, Push
    """
    try:
        updated_preferences = await client_service.update_preferences(
            user_id=current_user["id"],
            preferences=preferences
        )
        return updated_preferences
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/me/favorites/sites/{site_id}")
async def add_favorite_site(
        site_id: str,
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Ajouter un site aux favoris
    """
    try:
        await client_service.add_favorite_site(
            user_id=current_user["id"],
            site_id=site_id
        )
        return {"message": "Site ajouté aux favoris"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/me/favorites/sites/{site_id}")
async def remove_favorite_site(
        site_id: str,
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Retirer un site des favoris
    """
    try:
        await client_service.remove_favorite_site(
            user_id=current_user["id"],
            site_id=site_id
        )
        return {"message": "Site retiré des favoris"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/me/favorites/sites")
async def get_favorite_sites(
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Récupérer mes sites favoris
    """
    favorites = await client_service.get_favorite_sites(
        user_id=current_user["id"]
    )

    return {
        "favorite_sites": favorites,
        "total": len(favorites)
    }


@router.post("/me/favorites/activities/{activity_id}")
async def add_favorite_activity(
        activity_id: str,
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Ajouter une activité aux favoris
    """
    try:
        await client_service.add_favorite_activity(
            user_id=current_user["id"],
            activity_id=activity_id
        )
        return {"message": "Activité ajoutée aux favoris"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/me/favorites/activities/{activity_id}")
async def remove_favorite_activity(
        activity_id: str,
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Retirer une activité des favoris
    """
    try:
        await client_service.remove_favorite_activity(
            user_id=current_user["id"],
            activity_id=activity_id
        )
        return {"message": "Activité retirée des favoris"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.get("/me/favorites/activities")
async def get_favorite_activities(
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Récupérer mes activités favorites
    """
    favorites = await client_service.get_favorite_activities(
        user_id=current_user["id"]
    )

    return {
        "favorite_activities": favorites,
        "total": len(favorites)
    }


@router.get("/me/statistics", response_model=ClientStatistics)
async def get_my_statistics(
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Récupérer mes statistiques

    Inclut:
    - Nombre total de visites
    - Sites visités
    - Dépenses totales
    - Activités réalisées
    - Distance parcourue
    - Niveau de fidélité
    - Badges obtenus
    """
    statistics = await client_service.get_client_statistics(
        user_id=current_user["id"]
    )

    return statistics


@router.delete("/me/account")
async def delete_my_account(
        password: str = Query(..., description="Confirmation du mot de passe"),
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Supprimer mon compte

    Action irréversible:
    - Suppression de toutes les données personnelles
    - Conservation des données de transaction (obligation légale)
    - Annulation des réservations futures avec remboursement
    """
    try:
        await client_service.delete_account(
            user_id=current_user["id"],
            password=password
        )
        return {
            "message": "Compte supprimé avec succès",
            "refund_status": "processing"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/me/export-data")
async def export_my_data(
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Exporter toutes mes données (RGPD)

    Génère un fichier ZIP contenant:
    - Profil
    - Historique de visites
    - Réservations
    - Paiements
    - Communications
    """
    try:
        export_url = await client_service.export_user_data(
            user_id=current_user["id"]
        )
        return {
            "message": "Export en cours de génération",
            "download_url": export_url,
            "expires_in": "24 heures"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de l'export des données"
        )


@router.get("/me/dashboard")
async def get_my_dashboard(
        current_user: dict = Depends(get_current_user),
        client_service: ClientService = Depends()
):
    """
    Récupérer mon tableau de bord personnalisé

    Vue d'ensemble:
    - Prochaines réservations
    - Recommandations
    - Promotions personnalisées
    - Points de fidélité
    - Nouveaux badges
    """
    dashboard = await client_service.get_client_dashboard(
        user_id=current_user["id"]
    )

    return dashboard