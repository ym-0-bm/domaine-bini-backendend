from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from app.models.schemas import SiteCreate, SiteResponse, CreneauCreate, CreneauResponse
from app.deps import db_client
from app.routers.auth import get_current_user

router = APIRouter()


@router.get("/", response_model=List[SiteResponse])
async def get_all_sites(
        ville: Optional[str] = None,
        is_active: bool = True,
        skip: int = 0,
        limit: int = 100
):
    query = {"is_active": is_active}
    if ville:
        query["ville"] = {"$regex": ville, "$options": "i"}

    sites = await db_client.sites.find(query).skip(skip).limit(limit).to_list(length=limit)

    for site in sites:
        site["id"] = str(site["_id"])
        site.pop("_id")

    return sites


@router.get("/{site_id}", response_model=SiteResponse)
async def get_site(site_id: str):
    site = await db_client.sites.find_one({"_id": ObjectId(site_id)})

    if not site:
        raise HTTPException(status_code=404, detail="Site non trouvé")

    site["id"] = str(site["_id"])
    site.pop("_id")
    return site


@router.post("/", response_model=SiteResponse, status_code=201)
async def create_site(
        site: SiteCreate,
        current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["PDG", "COORDINATEUR"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    site_dict = site.dict()
    site_dict["created_at"] = datetime.utcnow()
    site_dict["is_active"] = True

    result = await db_client.sites.insert_one(site_dict)
    site_dict["id"] = str(result.inserted_id)
    site_dict.pop("_id", None)

    return SiteResponse(**site_dict)


@router.get("/{site_id}/creneaux", response_model=List[CreneauResponse])
async def get_site_creneaux(
        site_id: str,
        date_debut: Optional[datetime] = None,
        date_fin: Optional[datetime] = None
):
    query = {"site_id": site_id}

    if date_debut and date_fin:
        query["date"] = {"$gte": date_debut, "$lte": date_fin}
    elif date_debut:
        query["date"] = {"$gte": date_debut}

    creneaux = await db_client.creneaux.find(query).sort("date", 1).to_list(length=100)

    for creneau in creneaux:
        creneau["id"] = str(creneau["_id"])
        creneau.pop("_id")

    return creneaux


@router.post("/{site_id}/creneaux", response_model=CreneauResponse, status_code=201)
async def create_creneau(
        site_id: str,
        creneau: CreneauCreate,
        current_user: dict = Depends(get_current_user)
):
    if current_user["role"] not in ["PDG", "COORDINATEUR", "RESPONSABLE_SITE"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    site = await db_client.sites.find_one({"_id": ObjectId(site_id)})
    if not site:
        raise HTTPException(status_code=404, detail="Site non trouvé")

    creneau_dict = creneau.dict()
    creneau_dict["site_id"] = site_id
    creneau_dict["created_at"] = datetime.utcnow()

    result = await db_client.creneaux.insert_one(creneau_dict)
    creneau_dict["id"] = str(result.inserted_id)
    creneau_dict.pop("_id", None)

    return CreneauResponse(**creneau_dict)

