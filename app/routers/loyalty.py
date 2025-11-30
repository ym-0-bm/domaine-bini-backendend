# routers/loyalty.py - Programme de fidélité
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional

from app.schemas.loyalty import (
    LoyaltyProfileResponse,
    PointsHistoryResponse,
    RewardResponse,
    RewardListResponse,
    BadgeResponse,
    RedeemRewardRequest,
    VoucherResponse
)
from app.services.loyalty_service import LoyaltyService
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/loyalty", tags=["Programme de Fidélité"])


@router.get("/me", response_model=LoyaltyProfileResponse)
async def get_my_loyalty_profile(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer mon profil de fidélité

    Inclut:
    - Points actuels
    - Niveau de fidélité (bronze, silver, gold, platinum)
    - Points jusqu'au prochain niveau
    - Badges obtenus
    - Récompenses disponibles
    - Avantages du niveau actuel
    """
    profile = await loyalty_service.get_loyalty_profile(
        user_id=current_user["id"]
    )

    return profile


@router.get("/me/history", response_model=PointsHistoryResponse)
async def get_points_history(
        page: int = Query(1, ge=1),
        limit: int = Query(20, ge=1, le=100),
        type: Optional[str] = Query(None, description="earned, spent, expired"),
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Historique de mes points de fidélité

    Filtres:
    - **type**: earned (gagnés), spent (dépensés), expired (expirés)

    Chaque transaction inclut:
    - Date
    - Nombre de points
    - Type d'opération
    - Description
    - Source (visite, parrainage, promotion, etc.)
    """
    history = await loyalty_service.get_points_history(
        user_id=current_user["id"],
        page=page,
        limit=limit,
        transaction_type=type
    )

    return history


@router.get("/rewards", response_model=RewardListResponse)
async def get_available_rewards(
        page: int = Query(1, ge=1),
        limit: int = Query(20, ge=1, le=100),
        category: Optional[str] = Query(None, description="discount, free_visit, upgrade, gift"),
        min_points: Optional[int] = Query(None, ge=0),
        max_points: Optional[int] = Query(None, ge=0),
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer les récompenses disponibles

    Filtres:
    - **category**: Type de récompense
    - **min_points/max_points**: Fourchette de points

    Catégories:
    - **discount**: Réductions en pourcentage
    - **free_visit**: Entrées gratuites
    - **upgrade**: Surclassements
    - **gift**: Cadeaux et goodies
    """
    rewards = await loyalty_service.get_available_rewards(
        user_id=current_user["id"],
        page=page,
        limit=limit,
        category=category,
        min_points=min_points,
        max_points=max_points
    )

    return rewards


@router.get("/rewards/{reward_id}", response_model=RewardResponse)
async def get_reward_details(
        reward_id: str,
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer les détails d'une récompense

    Inclut:
    - Description complète
    - Points requis
    - Conditions d'utilisation
    - Date d'expiration
    - Sites applicables
    - Disponibilité
    """
    reward = await loyalty_service.get_reward_details(
        reward_id=reward_id,
        user_id=current_user["id"]
    )

    if not reward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Récompense non trouvée"
        )

    return reward


@router.post("/redeem", response_model=VoucherResponse, status_code=status.HTTP_201_CREATED)
async def redeem_reward(
        redeem_data: RedeemRewardRequest,
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Échanger des points contre une récompense

    - **reward_id**: ID de la récompense

    Retourne:
    - Code voucher
    - Points dépensés
    - Points restants
    - Instructions d'utilisation
    - Date d'expiration
    """
    try:
        voucher = await loyalty_service.redeem_reward(
            user_id=current_user["id"],
            reward_id=redeem_data.reward_id
        )
        return voucher
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me/vouchers")
async def get_my_vouchers(
        status: Optional[str] = Query(None, description="active, used, expired"),
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer mes bons de réduction

    - **status**: active, used, expired

    Chaque voucher inclut:
    - Code
    - Type de récompense
    - Valeur
    - Date d'expiration
    - Conditions d'utilisation
    """
    vouchers = await loyalty_service.get_user_vouchers(
        user_id=current_user["id"],
        status_filter=status
    )

    return {
        "vouchers": vouchers,
        "total": len(vouchers)
    }


@router.get("/me/badges", response_model=list[BadgeResponse])
async def get_my_badges(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer mes badges

    Types de badges:
    - **Explorer**: Visiter X sites différents
    - **Aventurier**: Faire X activités
    - **Fidèle**: X visites consécutives
    - **Ambassadeur**: Parrainer X amis
    - **Photographe**: Partager X photos
    - **Expert**: Noter X visites
    - **VIP**: Atteindre niveau Platinum
    """
    badges = await loyalty_service.get_user_badges(
        user_id=current_user["id"]
    )

    return badges


@router.get("/badges/all")
async def get_all_badges(
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer tous les badges disponibles

    Affiche les badges avec:
    - Description
    - Critères d'obtention
    - Progression actuelle
    - Récompense en points
    """
    badges = await loyalty_service.get_all_badges()

    return {
        "badges": badges,
        "total": len(badges)
    }


@router.get("/levels")
async def get_loyalty_levels(
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer les niveaux de fidélité

    Pour chaque niveau:
    - Nom (Bronze, Silver, Gold, Platinum)
    - Points requis
    - Avantages
    - Multiplicateur de points
    - Réductions
    - Accès prioritaire
    """
    levels = await loyalty_service.get_loyalty_levels()

    return {
        "levels": levels,
        "total": len(levels)
    }


@router.get("/me/progress")
async def get_my_progress(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer ma progression

    Inclut:
    - Progrès vers le niveau suivant
    - Badges en cours d'obtention
    - Challenges actifs
    - Statistiques
    """
    progress = await loyalty_service.get_user_progress(
        user_id=current_user["id"]
    )

    return progress


@router.post("/referral/generate")
async def generate_referral_code(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Générer mon code de parrainage

    Permet de parrainer des amis et gagner des points
    """
    referral_code = await loyalty_service.generate_referral_code(
        user_id=current_user["id"]
    )

    return {
        "referral_code": referral_code,
        "share_url": f"https://domainebini.ci/register?ref={referral_code}",
        "reward_points": 100,
        "message": "Partagez ce code avec vos amis"
    }


@router.get("/referral/me")
async def get_my_referrals(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer mes parrainages

    Liste des personnes parrainées et points gagnés
    """
    referrals = await loyalty_service.get_user_referrals(
        user_id=current_user["id"]
    )

    return {
        "referrals": referrals,
        "total_referrals": len(referrals),
        "total_points_earned": sum(r["points_earned"] for r in referrals)
    }


@router.post("/referral/apply")
async def apply_referral_code(
        referral_code: str = Query(..., description="Code de parrainage"),
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Appliquer un code de parrainage

    Bonus pour le parrain et le filleul
    """
    try:
        result = await loyalty_service.apply_referral_code(
            user_id=current_user["id"],
            referral_code=referral_code
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/challenges")
async def get_active_challenges(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer les challenges actifs

    Challenges temporaires pour gagner des points bonus:
    - Challenge du mois
    - Challenges saisonniers
    - Challenges spéciaux
    """
    challenges = await loyalty_service.get_active_challenges(
        user_id=current_user["id"]
    )

    return {
        "challenges": challenges,
        "total": len(challenges)
    }


@router.get("/leaderboard")
async def get_leaderboard(
        period: str = Query("month", description="week, month, year, all_time"),
        limit: int = Query(50, ge=1, le=100),
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer le classement des membres

    - **period**: Période (week, month, year, all_time)

    Affiche:
    - Top membres
    - Position de l'utilisateur actuel
    - Points totaux
    """
    leaderboard = await loyalty_service.get_leaderboard(
        period=period,
        limit=limit,
        user_id=current_user["id"]
    )

    return leaderboard


@router.get("/promotions")
async def get_loyalty_promotions(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Récupérer les promotions fidélité

    Offres spéciales basées sur:
    - Niveau de fidélité
    - Historique
    - Événements spéciaux
    """
    promotions = await loyalty_service.get_personalized_promotions(
        user_id=current_user["id"]
    )

    return {
        "promotions": promotions,
        "total": len(promotions)
    }


@router.get("/me/statistics")
async def get_loyalty_statistics(
        current_user: dict = Depends(get_current_user),
        loyalty_service: LoyaltyService = Depends()
):
    """
    Statistiques détaillées du programme de fidélité

    - Points gagnés/dépensés par période
    - Économies réalisées
    - Badges et niveau
    - Progression
    """
    stats = await loyalty_service.get_user_loyalty_stats(
        user_id=current_user["id"]
    )

    return stats