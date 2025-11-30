# routers/activities.py - Gestion des activités
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional, List

from app.schemas.activity import (
    ActivityResponse,
    ActivityListResponse,
    ActivityDetailResponse,
    ActivityBooking
)
from app.services.activity_service import ActivityService
from app.core.dependencies import get_current_user, get_current_user_optional

router = APIRouter(prefix="/activities", tags=["Activités"])


@router.get("", response_model=ActivityListResponse)
async def get_all_activities(
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=100),
        site_id: Optional[str] = Query(None, description="Filtrer par site"),
        category: Optional[str] = Query(None, description="Catégorie d'activité"),
        min_price: Optional[int] = Query(None, ge=0),
        max_price: Optional[int] = Query(None, ge=0),
        duration_min: Optional[int] = Query(None, ge=0, description="Durée minimale en minutes"),
        duration_max: Optional[int] = Query(None, ge=0, description="Durée maximale en minutes"),
        difficulty: Optional[str] = Query(None, description="Niveau: easy, medium, hard"),
        activity_service: ActivityService = Depends()
):
    """
    Récupérer la liste de toutes les activités

    Filtres disponibles:
    - **site_id**: Filtrer par site spécifique
    - **category**: nature, aventure, culture, sport, détente
    - **min_price/max_price**: Fourchette de prix en FCFA
    - **duration_min/max**: Durée en minutes
    - **difficulty**: Niveau de difficulté (easy, medium, hard)
    """
    activities = await activity_service.get_all_activities(
        page=page,
        limit=limit,
        site_id=site_id,
        category=category,
        min_price=min_price,
        max_price=max_price,
        duration_min=duration_min,
        duration_max=duration_max,
        difficulty=difficulty
    )

    return activities


@router.get("/{activity_id}", response_model=ActivityDetailResponse)
async def get_activity_details(
        activity_id: str,
        current_user: Optional[dict] = Depends(get_current_user_optional),
        activity_service: ActivityService = Depends()
):
    """
    Récupérer les détails complets d'une activité

    Inclut:
    - Description détaillée
    - Prérequis et équipements fournis
    - Photos et vidéos
    - Avis clients
    - Sites où l'activité est disponible
    - Disponibilités
    """
    activity = await activity_service.get_activity_by_id(
        activity_id=activity_id,
        user_id=current_user.get("id") if current_user else None
    )

    if not activity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activité non trouvée"
        )

    return activity


@router.get("/sites/{site_id}/activities")
async def get_site_activities(
        site_id: str,
        category: Optional[str] = Query(None),
        activity_service: ActivityService = Depends()
):
    """
    Récupérer toutes les activités d'un site spécifique

    - **category**: Filtrer par catégorie
    """
    activities = await activity_service.get_activities_by_site(
        site_id=site_id,
        category=category
    )

    return {
        "site_id": site_id,
        "activities": activities,
        "total": len(activities)
    }


@router.get("/popular")
async def get_popular_activities(
        limit: int = Query(10, ge=1, le=50),
        period: str = Query("month", description="week, month, year"),
        activity_service: ActivityService = Depends()
):
    """
    Récupérer les activités les plus populaires

    - **period**: Période d'analyse (week, month, year)
    - **limit**: Nombre d'activités à retourner
    """
    activities = await activity_service.get_popular_activities(
        limit=limit,
        period=period
    )

    return {
        "activities": activities,
        "total": len(activities),
        "period": period
    }


@router.get("/categories")
async def get_activity_categories(
        activity_service: ActivityService = Depends()
):
    """
    Récupérer toutes les catégories d'activités disponibles

    Retourne:
    - Liste des catégories
    - Nombre d'activités par catégorie
    - Icônes et descriptions
    """
    categories = await activity_service.get_categories()

    return {
        "categories": categories,
        "total": len(categories)
    }


@router.get("/{activity_id}/availability")
async def get_activity_availability(
        activity_id: str,
        site_id: str = Query(..., description="ID du site"),
        date: str = Query(..., description="Date au format YYYY-MM-DD"),
        activity_service: ActivityService = Depends()
):
    """
    Vérifier la disponibilité d'une activité

    - **site_id**: Site où l'activité est proposée
    - **date**: Date souhaitée

    Retourne les créneaux disponibles et la capacité
    """
    availability = await activity_service.get_availability(
        activity_id=activity_id,
        site_id=site_id,
        date=date
    )

    if not availability:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activité non disponible à cette date"
        )

    return availability


@router.get("/{activity_id}/reviews")
async def get_activity_reviews(
        activity_id: str,
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=50),
        sort: str = Query("recent", description="recent, rating_high, rating_low"),
        activity_service: ActivityService = Depends()
):
    """
    Récupérer les avis d'une activité

    - **sort**: Tri des avis (recent, rating_high, rating_low)
    """
    reviews = await activity_service.get_activity_reviews(
        activity_id=activity_id,
        page=page,
        limit=limit,
        sort_by=sort
    )

    return reviews


@router.get("/{activity_id}/similar")
async def get_similar_activities(
        activity_id: str,
        limit: int = Query(5, ge=1, le=20),
        activity_service: ActivityService = Depends()
):
    """
    Récupérer des activités similaires

    Basé sur:
    - Catégorie
    - Niveau de difficulté
    - Durée
    - Prix
    """
    activities = await activity_service.get_similar_activities(
        activity_id=activity_id,
        limit=limit
    )

    return {
        "activities": activities,
        "total": len(activities)
    }


@router.get("/search")
async def search_activities(
        q: str = Query(..., min_length=2, description="Terme de recherche"),
        category: Optional[str] = Query(None),
        site_id: Optional[str] = Query(None),
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=50),
        activity_service: ActivityService = Depends()
):
    """
    Rechercher des activités

    - **q**: Terme de recherche
    - **category**: Filtrer par catégorie
    - **site_id**: Filtrer par site
    """
    results = await activity_service.search_activities(
        query=q,
        category=category,
        site_id=site_id,
        page=page,
        limit=limit
    )

    return results


@router.get("/{activity_id}/requirements")
async def get_activity_requirements(
        activity_id: str,
        activity_service: ActivityService = Depends()
):
    """
    Récupérer les prérequis d'une activité

    Retourne:
    - Âge minimum/maximum
    - Condition physique requise
    - Équipements nécessaires
    - Restrictions médicales
    - Ce qui est fourni/inclus
    """
    requirements = await activity_service.get_requirements(activity_id)

    if not requirements:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Activité non trouvée"
        )

    return requirements


@router.get("/featured")
async def get_featured_activities(
        limit: int = Query(6, ge=1, le=20),
        activity_service: ActivityService = Depends()
):
    """
    Récupérer les activités mises en avant

    Activités sélectionnées par l'équipe
    """
    activities = await activity_service.get_featured_activities(limit=limit)

    return {
        "activities": activities,
        "total": len(activities)
    }


@router.post("/{activity_id}/book", status_code=status.HTTP_201_CREATED)
async def book_activity(
        activity_id: str,
        booking_data: ActivityBooking,
        current_user: dict = Depends(get_current_user),
        activity_service: ActivityService = Depends()
):
    """
    Réserver une activité (dans le cadre d'une réservation de site)

    Note: Cette route est utilisée pour ajouter une activité à une réservation existante
    """
    try:
        booking = await activity_service.book_activity(
            activity_id=activity_id,
            user_id=current_user["id"],
            booking_data=booking_data
        )
        return booking
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/recommendations/me")
async def get_recommended_activities(
        limit: int = Query(10, ge=1, le=20),
        current_user: dict = Depends(get_current_user),
        activity_service: ActivityService = Depends()
):
    """
    Recommandations d'activités personnalisées

    Basé sur:
    - Historique de réservations
    - Préférences utilisateur
    - Activités populaires
    """
    recommendations = await activity_service.get_personalized_recommendations(
        user_id=current_user["id"],
        limit=limit
    )

    return {
        "recommendations": recommendations,
        "total": len(recommendations)
    }