# routers/multimedia.py - Router pour la gestion des contenus multimédia
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional, List

from app.schemas.multimedia import (
    Photo360Response,
    VideoResponse,
    AudioGuideResponse,
    InteractiveMapResponse,
    GalleryResponse
)
from app.services.multimedia_service import MultimediaService
from app.core.dependencies import get_current_user_optional

router = APIRouter(prefix="/multimedia", tags=["Contenus Multimédia"])


@router.get("/sites/{site_id}/360", response_model=List[Photo360Response])
async def get_site_360_photos(
        site_id: str,
        location: Optional[str] = Query(None, description="Filtrer par emplacement"),
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les photos 360° d'un site

    - **location**: entrance, main_area, viewpoint, restaurant, etc.

    Chaque photo inclut:
    - URL haute résolution
    - Hotspots interactifs
    - Informations de navigation
    - Métadonnées (date, heure, conditions)
    """
    photos = await multimedia_service.get_360_photos(
        site_id=site_id,
        location=location
    )

    return photos


@router.get("/sites/{site_id}/360/{photo_id}")
async def get_360_photo_details(
        site_id: str,
        photo_id: str,
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les détails d'une photo 360°

    Inclut:
    - URL full resolution
    - Hotspots avec coordonnées
    - Liens vers autres vues
    - Informations contextuelles
    """
    photo = await multimedia_service.get_360_photo_details(
        site_id=site_id,
        photo_id=photo_id
    )

    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo 360° non trouvée"
        )

    return photo


@router.get("/sites/{site_id}/videos", response_model=List[VideoResponse])
async def get_site_videos(
        site_id: str,
        category: Optional[str] = Query(None, description="presentation, tour, activities, testimonials"),
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les vidéos d'un site

    Catégories:
    - **presentation**: Vidéo de présentation du site
    - **tour**: Visite guidée virtuelle
    - **activities**: Démonstration des activités
    - **testimonials**: Témoignages clients
    """
    videos = await multimedia_service.get_site_videos(
        site_id=site_id,
        category=category
    )

    return videos


@router.get("/sites/{site_id}/videos/{video_id}")
async def get_video_details(
        site_id: str,
        video_id: str,
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les détails d'une vidéo

    Inclut:
    - URLs multiples qualités (360p, 720p, 1080p)
    - Sous-titres disponibles
    - Durée et chapitres
    - Statistiques de vues
    """
    video = await multimedia_service.get_video_details(
        site_id=site_id,
        video_id=video_id
    )

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vidéo non trouvée"
        )

    return video


@router.get("/sites/{site_id}/audio-guides", response_model=List[AudioGuideResponse])
async def get_site_audio_guides(
        site_id: str,
        language: str = Query("fr", description="Code langue: fr, en, es"),
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les audio-guides d'un site

    - **language**: Langue de l'audio-guide (fr, en, es)

    Chaque guide inclut:
    - Pistes audio par point d'intérêt
    - Transcriptions
    - Durée totale
    - Carte de parcours
    """
    guides = await multimedia_service.get_audio_guides(
        site_id=site_id,
        language=language
    )

    return guides


@router.get("/sites/{site_id}/audio-guides/{guide_id}")
async def get_audio_guide_details(
        site_id: str,
        guide_id: str,
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les détails d'un audio-guide

    Inclut:
    - Liste complète des pistes
    - Parcours recommandé
    - Durée par étape
    - Points d'intérêt associés
    """
    guide = await multimedia_service.get_audio_guide_details(
        site_id=site_id,
        guide_id=guide_id
    )

    if not guide:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audio-guide non trouvé"
        )

    return guide


@router.get("/sites/{site_id}/audio-guides/{guide_id}/track/{track_number}")
async def get_audio_track(
        site_id: str,
        guide_id: str,
        track_number: int,
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer une piste audio spécifique

    Retourne:
    - URL de streaming audio
    - Transcription
    - Images associées
    - Coordonnées GPS du point d'intérêt
    """
    track = await multimedia_service.get_audio_track(
        site_id=site_id,
        guide_id=guide_id,
        track_number=track_number
    )

    if not track:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Piste audio non trouvée"
        )

    return track


@router.get("/sites/{site_id}/map", response_model=InteractiveMapResponse)
async def get_site_interactive_map(
        site_id: str,
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer la carte interactive d'un site

    Inclut:
    - Données cartographiques (GeoJSON)
    - Points d'intérêt
    - Parcours recommandés
    - Zones d'activités
    - Services (toilettes, restaurants, premiers secours)
    - Accessibilité PMR
    """
    map_data = await multimedia_service.get_interactive_map(site_id)

    if not map_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carte non disponible pour ce site"
        )

    return map_data


@router.get("/sites/{site_id}/map/routes")
async def get_site_routes(
        site_id: str,
        difficulty: Optional[str] = Query(None, description="easy, medium, hard"),
        duration: Optional[int] = Query(None, description="Durée max en minutes"),
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les parcours d'un site

    Filtres:
    - **difficulty**: Niveau de difficulté
    - **duration**: Durée maximale en minutes

    Chaque parcours inclut:
    - Tracé GPS
    - Points d'intérêt
    - Distance et dénivelé
    - Durée estimée
    - Photos
    """
    routes = await multimedia_service.get_site_routes(
        site_id=site_id,
        difficulty=difficulty,
        max_duration=duration
    )

    return {
        "routes": routes,
        "total": len(routes)
    }


@router.get("/sites/{site_id}/gallery", response_model=GalleryResponse)
async def get_site_gallery(
        site_id: str,
        page: int = Query(1, ge=1),
        limit: int = Query(20, ge=1, le=100),
        category: Optional[str] = Query(None, description="landscape, activities, wildlife, people"),
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer la galerie photos d'un site

    - **category**: Type de photos (landscape, activities, wildlife, people)

    Photos optimisées pour le web avec:
    - Thumbnails
    - Résolutions multiples
    - Métadonnées EXIF
    - Tags et descriptions
    """
    gallery = await multimedia_service.get_site_gallery(
        site_id=site_id,
        page=page,
        limit=limit,
        category=category
    )

    return gallery


@router.get("/sites/{site_id}/gallery/{photo_id}")
async def get_gallery_photo(
        site_id: str,
        photo_id: str,
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer une photo de la galerie

    Inclut:
    - URL haute résolution
    - Métadonnées
    - Photos similaires
    - Localisation sur la carte
    """
    photo = await multimedia_service.get_gallery_photo(
        site_id=site_id,
        photo_id=photo_id
    )

    if not photo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo non trouvée"
        )

    return photo


@router.get("/sites/{site_id}/vr-tour")
async def get_vr_tour(
        site_id: str,
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer la visite VR d'un site

    Compatible avec:
    - WebVR (navigateur)
    - Oculus Quest
    - HTC Vive
    - Cardboard

    Retourne:
    - Scene VR complète
    - Points de téléportation
    - Objets interactifs
    - Audio spatial
    """
    vr_tour = await multimedia_service.get_vr_tour(site_id)

    if not vr_tour:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Visite VR non disponible"
        )

    return vr_tour


@router.post("/sites/{site_id}/360/{photo_id}/view")
async def track_360_view(
        site_id: str,
        photo_id: str,
        current_user: Optional[dict] = Depends(get_current_user_optional),
        multimedia_service: MultimediaService = Depends()
):
    """
    Enregistrer la consultation d'une photo 360°

    Utilisé pour les statistiques et recommandations
    """
    await multimedia_service.track_view(
        site_id=site_id,
        photo_id=photo_id,
        user_id=current_user.get("id") if current_user else None
    )

    return {"message": "Vue enregistrée"}


@router.get("/languages")
async def get_available_languages(
        multimedia_service: MultimediaService = Depends()
):
    """
    Récupérer les langues disponibles

    Liste toutes les langues pour:
    - Audio-guides
    - Sous-titres vidéos
    - Descriptions
    """
    languages = await multimedia_service.get_available_languages()

    return {
        "languages": languages,
        "total": len(languages)
    }


@router.get("/sites/{site_id}/download-package")
async def download_offline_package(
        site_id: str,
        language: str = Query("fr", description="Langue du contenu"),
        quality: str = Query("medium", description="low, medium, high"),
        current_user: dict = Depends(get_current_user_optional),
        multimedia_service: MultimediaService = Depends()
):
    """
    Télécharger un package hors-ligne

    Contient:
    - Carte interactive
    - Audio-guides
    - Photos sélectionnées
    - Informations pratiques

    Pour consultation sans connexion internet
    """
    try:
        package_url = await multimedia_service.generate_offline_package(
            site_id=site_id,
            language=language,
            quality=quality,
            user_id=current_user.get("id") if current_user else None
        )

        return {
            "download_url": package_url,
            "expires_in": "24 heures",
            "size_mb": "estimated_size"
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )