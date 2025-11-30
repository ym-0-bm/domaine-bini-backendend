# app/routers/analytics.py - Router pour les analytics et tableaux de bord
from fastapi import APIRouter, Depends, HTTPException, Query, status, Body
from typing import Optional, List
from datetime import date

from app.schemas.analytics import (
    ClientDashboardResponse,
    RecommendationResponse,
    ReviewCreate,
    ReviewResponse,
    ReviewListResponse,
    SiteStatisticsResponse,
    UserInsightsResponse
)
from app.services.analytics_service import AnalyticsService
from app.core.dependencies import get_current_user, get_current_user_optional

router = APIRouter(prefix="/analytics", tags=["Analytics & Dashboard"])


@router.get("/me/dashboard", response_model=ClientDashboardResponse)
async def get_my_dashboard(
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Tableau de bord personnel

    Vue d'ensemble complète:
    - Statistiques de visite
    - Dépenses totales
    - Programme de fidélité
    - Prochaines réservations
    - Recommandations personnalisées
    - Nouveautés et promotions
    - Sites favoris
    - Activités préférées
    """
    dashboard = await analytics_service.get_client_dashboard(
        user_id=current_user["id"]
    )

    return dashboard


@router.get("/me/recommendations", response_model=List[RecommendationResponse])
async def get_recommendations(
        limit: int = Query(10, ge=1, le=50, description="Nombre de recommandations"),
        type: Optional[str] = Query(None, description="sites, activities, packages"),
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Recommandations personnalisées (IA)

    - **type**: sites, activities, packages

    Basé sur:
    - Historique de visites
    - Préférences déclarées
    - Comportement similaire d'autres utilisateurs
    - Tendances saisonnières
    - Nouvelles offres

    Algorithme de recommandation utilisant le ML
    """
    recommendations = await analytics_service.get_personalized_recommendations(
        user_id=current_user["id"],
        limit=limit,
        recommendation_type=type
    )

    return recommendations


@router.post("/reviews", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def create_review(
        review_data: ReviewCreate,
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Créer un avis sur une visite

    - **reservation_id**: ID de la réservation
    - **rating**: Note de 1 à 5
    - **comment**: Commentaire détaillé
    - **photos**: URLs de photos (optionnel)
    - **aspects**: Notes détaillées (accueil, propreté, activités, etc.)

    Gagnez des points de fidélité en laissant un avis !
    """
    try:
        review = await analytics_service.create_review(
            user_id=current_user["id"],
            review_data=review_data
        )
        return review
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/sites/{site_id}/reviews", response_model=ReviewListResponse)
async def get_site_reviews(
        site_id: str,
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=50),
        sort: str = Query("recent", description="recent, rating_high, rating_low, helpful"),
        rating: Optional[int] = Query(None, ge=1, le=5, description="Filtrer par note"),
        analytics_service: AnalyticsService = Depends()
):
    """
    Récupérer les avis d'un site

    - **sort**: Tri (recent, rating_high, rating_low, helpful)
    - **rating**: Filtrer par note (1-5)

    Inclut:
    - Note moyenne
    - Distribution des notes
    - Avis vérifiés
    - Photos des visiteurs
    """
    reviews = await analytics_service.get_site_reviews(
        site_id=site_id,
        page=page,
        limit=limit,
        sort_by=sort,
        rating_filter=rating
    )

    return reviews


@router.get("/reviews/{review_id}", response_model=ReviewResponse)
async def get_review_details(
        review_id: str,
        analytics_service: AnalyticsService = Depends()
):
    """
    Récupérer les détails d'un avis
    """
    review = await analytics_service.get_review_by_id(review_id)

    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Avis non trouvé"
        )

    return review


@router.put("/reviews/{review_id}")
async def update_review(
        review_id: str,
        review_data: ReviewCreate,
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Modifier mon avis

    Possible dans les 30 jours suivant la publication
    """
    try:
        review = await analytics_service.update_review(
            review_id=review_id,
            user_id=current_user["id"],
            review_data=review_data
        )
        return review
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/reviews/{review_id}")
async def delete_review(
        review_id: str,
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Supprimer mon avis
    """
    try:
        await analytics_service.delete_review(
            review_id=review_id,
            user_id=current_user["id"]
        )
        return {"message": "Avis supprimé"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/reviews/{review_id}/helpful")
async def mark_review_helpful(
        review_id: str,
        helpful: bool = Body(..., embed=True),
        current_user: Optional[dict] = Depends(get_current_user_optional),
        analytics_service: AnalyticsService = Depends()
):
    """
    Marquer un avis comme utile

    - **helpful**: true (utile) ou false (pas utile)
    """
    try:
        await analytics_service.mark_review_helpful(
            review_id=review_id,
            user_id=current_user.get("id") if current_user else None,
            is_helpful=helpful
        )
        return {"message": "Vote enregistré"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/reviews/{review_id}/report")
async def report_review(
        review_id: str,
        reason: str = Body(..., embed=True, min_length=10),
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Signaler un avis inapproprié

    - **reason**: Raison du signalement
    """
    try:
        await analytics_service.report_review(
            review_id=review_id,
            user_id=current_user["id"],
            reason=reason
        )
        return {"message": "Avis signalé. Merci pour votre contribution."}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/sites/{site_id}/stats", response_model=SiteStatisticsResponse)
async def get_site_statistics(
        site_id: str,
        period: Optional[str] = Query("month", description="week, month, year"),
        analytics_service: AnalyticsService = Depends()
):
    """
    Statistiques publiques d'un site

    - **period**: Période d'analyse

    Inclut:
    - Nombre de visiteurs
    - Note moyenne
    - Activités populaires
    - Heures de pointe
    - Tendances de fréquentation
    - Distribution des avis
    """
    stats = await analytics_service.get_site_public_statistics(
        site_id=site_id,
        period=period
    )

    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Site non trouvé"
        )

    return stats


@router.get("/me/insights", response_model=UserInsightsResponse)
async def get_my_insights(
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Insights personnalisés (IA)

    Analyse approfondie avec:
    - Profil de voyageur
    - Préférences détectées
    - Suggestions d'optimisation budget
    - Meilleurs moments pour visiter
    - Comparaison avec utilisateurs similaires
    - Objectifs de fidélité
    """
    insights = await analytics_service.get_user_insights(
        user_id=current_user["id"]
    )

    return insights


@router.get("/trends")
async def get_trending_destinations(
        period: str = Query("week", description="week, month, season"),
        limit: int = Query(10, ge=1, le=20),
        analytics_service: AnalyticsService = Depends()
):
    """
    Destinations tendance

    - **period**: Période d'analyse

    Sites les plus populaires actuellement
    """
    trends = await analytics_service.get_trending_destinations(
        period=period,
        limit=limit
    )

    return {
        "trending": trends,
        "total": len(trends),
        "period": period
    }


@router.get("/comparisons")
async def compare_sites(
        site_ids: List[str] = Query(..., description="IDs des sites à comparer"),
        analytics_service: AnalyticsService = Depends()
):
    """
    Comparer plusieurs sites

    - **site_ids**: Liste d'IDs de sites (2-5)

    Comparaison sur:
    - Prix
    - Notes
    - Activités
    - Affluence
    - Avis
    """
    if len(site_ids) < 2 or len(site_ids) > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Comparez entre 2 et 5 sites"
        )

    comparison = await analytics_service.compare_sites(site_ids)

    return comparison


@router.get("/me/year-in-review")
async def get_year_in_review(
        year: int = Query(..., ge=2020, description="Année"),
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Récapitulatif annuel personnalisé

    - **year**: Année à analyser

    Résumé de l'année avec:
    - Sites visités
    - Activités réalisées
    - Distance parcourue
    - Moments forts
    - Photos favorites
    - Économies réalisées
    - Impact environnemental
    """
    review = await analytics_service.get_year_in_review(
        user_id=current_user["id"],
        year=year
    )

    return review


@router.get("/sentiment-analysis")
async def get_sentiment_analysis(
        site_id: Optional[str] = Query(None, description="Site spécifique"),
        period: str = Query("month", description="week, month, quarter, year"),
        analytics_service: AnalyticsService = Depends()
):
    """
    Analyse de sentiment des avis (IA)

    - **site_id**: Site spécifique (optionnel)
    - **period**: Période d'analyse

    Analyse par IA des avis pour:
    - Sentiment général (positif, neutre, négatif)
    - Thèmes récurrents
    - Points forts et points faibles
    - Évolution dans le temps
    - Mots-clés principaux
    """
    analysis = await analytics_service.analyze_sentiment(
        site_id=site_id,
        period=period
    )

    return analysis


@router.get("/predictions")
async def get_predictions(
        site_id: str = Query(..., description="ID du site"),
        prediction_type: str = Query("occupancy", description="occupancy, revenue, visitors"),
        days_ahead: int = Query(30, ge=1, le=90, description="Jours à prédire"),
        analytics_service: AnalyticsService = Depends()
):
    """
    Prédictions IA

    - **site_id**: Site à analyser
    - **prediction_type**: Type de prédiction (occupancy, revenue, visitors)
    - **days_ahead**: Horizon de prédiction (1-90 jours)

    Prédictions basées sur:
    - Historique
    - Saisonnalité
    - Événements
    - Tendances
    - Facteurs externes (météo, vacances, etc.)
    """
    predictions = await analytics_service.get_predictions(
        site_id=site_id,
        prediction_type=prediction_type,
        days_ahead=days_ahead
    )

    return predictions


@router.get("/best-times-to-visit/{site_id}")
async def get_best_times_to_visit(
        site_id: str,
        months: int = Query(6, ge=1, le=12, description="Mois à analyser"),
        analytics_service: AnalyticsService = Depends()
):
    """
    Meilleurs moments pour visiter un site

    - **months**: Nombre de mois à l'avance

    Recommandations basées sur:
    - Affluence attendue
    - Météo
    - Prix
    - Événements spéciaux
    - Expérience optimale
    """
    best_times = await analytics_service.get_best_visit_times(
        site_id=site_id,
        months_ahead=months
    )

    return best_times


@router.get("/me/carbon-footprint")
async def get_carbon_footprint(
        current_user: dict = Depends(get_current_user),
        analytics_service: AnalyticsService = Depends()
):
    """
    Empreinte carbone de mes voyages

    Calcul de l'impact environnemental:
    - CO2 émis (transport)
    - Compensation suggérée
    - Comparaison moyenne
    - Conseils éco-responsables
    """
    footprint = await analytics_service.calculate_carbon_footprint(
        user_id=current_user["id"]
    )

    return footprint


@router.get("/impact-report")
async def get_impact_report(
        analytics_service: AnalyticsService = Depends()
):
    """
    Rapport d'impact Domaine Bini

    Impact collectif de la plateforme:
    - Visiteurs accueillis
    - Économie locale soutenue
    - Emplois créés
    - Conservation environnementale
    - Projets communautaires
    """
    report = await analytics_service.get_impact_report()

    return report