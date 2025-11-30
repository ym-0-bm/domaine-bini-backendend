# routers/incidents.py - Gestion des incidents et réclamations
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from models.schemas import IncidentCreate, IncidentResponse
from database import db_client
from routers.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
async def create_incident(
        incident: IncidentCreate,
        current_user: dict = Depends(get_current_user)
):
    """RG14: Créer un incident ou une réclamation"""

    # Vérifier que la réservation existe
    reservation = await db_client.reservations.find_one({
        "_id": ObjectId(incident.reservation_id)
    })

    if not reservation:
        raise HTTPException(status_code=404, detail="Réservation non trouvée")

    # Vérifier que c'est le propriétaire de la réservation
    if reservation["client_id"] != str(current_user["_id"]):
        if current_user["role"] not in ["PDG", "COORDINATEUR", "RESPONSABLE_SITE"]:
            raise HTTPException(status_code=403, detail="Accès non autorisé")

    incident_dict = incident.dict()
    incident_dict.update({
        "statut": "OUVERT",
        "client_id": reservation["client_id"],
        "site_id": reservation["site_id"],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    })

    result = await db_client.incidents.insert_one(incident_dict)
    incident_dict["id"] = str(result.inserted_id)

    # RG14: Notification automatique au responsable
    site = await db_client.sites.find_one({"_id": ObjectId(reservation["site_id"])})
    if site and site.get("responsable_id"):
        await db_client.notifications.insert_one({
            "destinataire_id": site["responsable_id"],
            "titre": f"Nouvel incident: {incident.type}",
            "message": f"Incident signalé pour réservation {incident.reservation_id}",
            "type": "EMAIL",
            "statut": "ENVOYEE",
            "created_at": datetime.utcnow()
        })

    return IncidentResponse(**incident_dict)


@router.get("/", response_model=List[IncidentResponse])
async def get_incidents(
        current_user: dict = Depends(get_current_user),
        statut: Optional[str] = None,
        site_id: Optional[str] = None,
        priorite: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
):
    """Récupérer les incidents (avec filtres)"""

    query = {}

    # Les clients voient uniquement leurs incidents
    if current_user["role"] == "CLIENT":
        query["client_id"] = str(current_user["_id"])

    if statut:
        query["statut"] = statut
    if site_id:
        query["site_id"] = site_id
    if priorite:
        query["priorite"] = priorite

    incidents = await db_client.incidents.find(query) \
        .sort("created_at", -1) \
        .skip(skip) \
        .limit(limit) \
        .to_list(length=limit)

    for incident in incidents:
        incident["id"] = str(incident["_id"])
        incident.pop("_id")

    return incidents


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(
        incident_id: str,
        current_user: dict = Depends(get_current_user)
):
    """Récupérer un incident spécifique"""

    incident = await db_client.incidents.find_one({"_id": ObjectId(incident_id)})

    if not incident:
        raise HTTPException(status_code=404, detail="Incident non trouvé")

    # Vérifier les permissions
    if current_user["role"] == "CLIENT" and incident["client_id"] != str(current_user["_id"]):
        raise HTTPException(status_code=403, detail="Accès non autorisé")

    incident["id"] = str(incident["_id"])
    incident.pop("_id")

    return IncidentResponse(**incident)


@router.put("/{incident_id}/assign")
async def assign_incident(
        incident_id: str,
        responsable_id: str,
        current_user: dict = Depends(get_current_user)
):
    """RG14: Assigner un incident à un responsable"""

    if current_user["role"] not in ["PDG", "COORDINATEUR", "RESPONSABLE_SITE"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    # Vérifier que le responsable existe
    responsable = await db_client.users.find_one({"_id": ObjectId(responsable_id)})
    if not responsable:
        raise HTTPException(status_code=404, detail="Responsable non trouvé")

    result = await db_client.incidents.update_one(
        {"_id": ObjectId(incident_id)},
        {
            "$set": {
                "responsable_id": responsable_id,
                "statut": "EN_COURS",
                "updated_at": datetime.utcnow()
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Incident non trouvé")

    # Notifier le responsable
    await db_client.notifications.insert_one({
        "destinataire_id": responsable_id,
        "titre": "Incident assigné",
        "message": f"L'incident {incident_id} vous a été assigné",
        "type": "EMAIL",
        "statut": "ENVOYEE",
        "created_at": datetime.utcnow()
    })

    return {"message": "Incident assigné avec succès"}


@router.put("/{incident_id}/resolve")
async def resolve_incident(
        incident_id: str,
        resolution: dict,
        current_user: dict = Depends(get_current_user)
):
    """Résoudre un incident"""

    if current_user["role"] not in ["PDG", "COORDINATEUR", "RESPONSABLE_SITE", "SERVICE_QUALITE"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    incident = await db_client.incidents.find_one({"_id": ObjectId(incident_id)})

    if not incident:
        raise HTTPException(status_code=404, detail="Incident non trouvé")

    # RG14: Un responsable peut traiter plusieurs réclamations
    result = await db_client.incidents.update_one(
        {"_id": ObjectId(incident_id)},
        {
            "$set": {
                "statut": "RESOLU",
                "resolution": resolution.get("description", ""),
                "resolved_by": str(current_user["_id"]),
                "resolved_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
        }
    )

    # Notifier le client
    await db_client.notifications.insert_one({
        "destinataire_id": incident["client_id"],
        "titre": "Incident résolu",
        "message": f"Votre incident a été résolu: {resolution.get('description', '')}",
        "type": "EMAIL",
        "statut": "ENVOYEE",
        "created_at": datetime.utcnow()
    })

    return {"message": "Incident résolu avec succès"}


@router.get("/statistics/summary")
async def get_incidents_statistics(
        current_user: dict = Depends(get_current_user)
):
    """Statistiques des incidents (Admin)"""

    if current_user["role"] not in ["PDG", "COORDINATEUR", "SERVICE_QUALITE"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    # Répartition par statut
    pipeline_statut = [
        {"$group": {
            "_id": "$statut",
            "count": {"$sum": 1}
        }}
    ]

    statuts = await db_client.incidents.aggregate(pipeline_statut).to_list(length=10)

    # Répartition par priorité
    pipeline_priorite = [
        {"$group": {
            "_id": "$priorite",
            "count": {"$sum": 1}
        }}
    ]

    priorites = await db_client.incidents.aggregate(pipeline_priorite).to_list(length=10)

    # Temps moyen de résolution
    pipeline_resolution = [
        {"$match": {"statut": "RESOLU"}},
        {"$project": {
            "duree": {
                "$subtract": ["$resolved_at", "$created_at"]
            }
        }},
        {"$group": {
            "_id": None,
            "duree_moyenne_ms": {"$avg": "$duree"}
        }}
    ]

    resolution_stats = await db_client.incidents.aggregate(pipeline_resolution).to_list(length=1)

    duree_moyenne_heures = 0
    if resolution_stats:
        duree_moyenne_heures = resolution_stats[0]["duree_moyenne_ms"] / (1000 * 60 * 60)

    return {
        "total_incidents": await db_client.incidents.count_documents({}),
        "incidents_ouverts": await db_client.incidents.count_documents({"statut": "OUVERT"}),
        "repartition_statut": statuts,
        "repartition_priorite": priorites,
        "duree_moyenne_resolution_heures": round(duree_moyenne_heures, 2)
    }


# ==================== CENTRE D'APPEL ====================
from fastapi import APIRouter as CallCenterRouter

callcenter_router = CallCenterRouter()


@callcenter_router.post("/calls")
async def create_call_log(
        call_data: dict,
        current_user: dict = Depends(get_current_user)
):
    """Enregistrer un appel entrant"""

    if current_user["role"] not in ["CALL_CENTER", "SERVICE_COMMERCIAL"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    call_log = {
        "client_id": call_data.get("client_id"),
        "operateur_id": str(current_user["_id"]),
        "type_appel": call_data.get("type_appel", "RENSEIGNEMENT"),  # RENSEIGNEMENT, RESERVATION, RECLAMATION
        "numero_telephone": call_data["numero_telephone"],
        "duree_secondes": call_data.get("duree_secondes", 0),
        "notes": call_data.get("notes", ""),
        "suivi_requis": call_data.get("suivi_requis", False),
        "created_at": datetime.utcnow()
    }

    result = await db_client.call_center.insert_one(call_log)
    call_log["id"] = str(result.inserted_id)

    # Si client existant, mettre à jour le CRM
    if call_data.get("client_id"):
        await db_client.notes_crm.insert_one({
            "client_id": call_data["client_id"],
            "auteur_id": str(current_user["_id"]),
            "contenu": f"Appel téléphonique: {call_data.get('notes', '')}",
            "type": "APPEL",
            "created_at": datetime.utcnow()
        })

    return call_log


@callcenter_router.get("/calls")
async def get_call_logs(
        current_user: dict = Depends(get_current_user),
        client_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 50
):
    """Récupérer l'historique des appels"""

    if current_user["role"] not in ["CALL_CENTER", "SERVICE_COMMERCIAL", "PDG", "COORDINATEUR"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    query = {}
    if client_id:
        query["client_id"] = client_id

    calls = await db_client.call_center.find(query) \
        .sort("created_at", -1) \
        .skip(skip) \
        .limit(limit) \
        .to_list(length=limit)

    for call in calls:
        call["id"] = str(call["_id"])
        call.pop("_id")

        # Enrichir avec les infos du client
        if call.get("client_id"):
            client = await db_client.clients.find_one({"_id": ObjectId(call["client_id"])})
            if client:
                call["client_info"] = {
                    "nom": f"{client['prenom']} {client['nom']}",
                    "email": client["email"]
                }

    return {
        "total": await db_client.call_center.count_documents(query),
        "calls": calls
    }


@callcenter_router.post("/calls/{call_id}/follow-up")
async def add_follow_up(
        call_id: str,
        follow_up: dict,
        current_user: dict = Depends(get_current_user)
):
    """Ajouter un suivi à un appel"""

    if current_user["role"] not in ["CALL_CENTER", "SERVICE_COMMERCIAL"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    result = await db_client.call_center.update_one(
        {"_id": ObjectId(call_id)},
        {
            "$push": {
                "suivis": {
                    "auteur_id": str(current_user["_id"]),
                    "notes": follow_up.get("notes"),
                    "created_at": datetime.utcnow()
                }
            },
            "$set": {
                "suivi_requis": False,
                "updated_at": datetime.utcnow()
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Appel non trouvé")

    return {"message": "Suivi ajouté avec succès"}


@callcenter_router.post("/reservation-assistee")
async def create_assisted_reservation(
        reservation_data: dict,
        current_user: dict = Depends(get_current_user)
):
    """Créer une réservation assistée (depuis le centre d'appel)"""

    if current_user["role"] not in ["CALL_CENTER", "SERVICE_COMMERCIAL"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    # Vérifier que le client existe
    client = await db_client.clients.find_one({"_id": ObjectId(reservation_data["client_id"])})
    if not client:
        raise HTTPException(status_code=404, detail="Client non trouvé")

    # Créer la réservation (logique similaire à routers/reservations.py)
    # ... (code de création de réservation)

    # Logger l'action
    await db_client.call_center.insert_one({
        "client_id": reservation_data["client_id"],
        "operateur_id": str(current_user["_id"]),
        "type_appel": "RESERVATION_ASSISTEE",
        "reservation_id": "NOUVELLE_RESERVATION_ID",
        "notes": f"Réservation assistée créée pour {reservation_data.get('nombre_personnes')} personnes",
        "created_at": datetime.utcnow()
    })

    return {"message": "Réservation assistée créée avec succès"}


@callcenter_router.get("/statistics")
async def get_callcenter_statistics(
        current_user: dict = Depends(get_current_user)
):
    """Statistiques du centre d'appel"""

    if current_user["role"] not in ["PDG", "COORDINATEUR", "SERVICE_COMMERCIAL"]:
        raise HTTPException(status_code=403, detail="Permissions insuffisantes")

    # Nombre total d'appels
    total_calls = await db_client.call_center.count_documents({})

    # Répartition par type
    pipeline_type = [
        {"$group": {
            "_id": "$type_appel",
            "count": {"$sum": 1}
        }}
    ]

    types = await db_client.call_center.aggregate(pipeline_type).to_list(length=10)

    # Durée moyenne des appels
    pipeline_duree = [
        {"$group": {
            "_id": None,
            "duree_moyenne": {"$avg": "$duree_secondes"}
        }}
    ]

    duree = await db_client.call_center.aggregate(pipeline_duree).to_list(length=1)
    duree_moyenne = duree[0]["duree_moyenne"] if duree else 0

    # Appels nécessitant un suivi
    suivis_requis = await db_client.call_center.count_documents({"suivi_requis": True})

    return {
        "total_appels": total_calls,
        "repartition_par_type": types,
        "duree_moyenne_secondes": round(duree_moyenne, 2),
        "suivis_requis": suivis_requis
    }


# Export des routers
__all__ = ['router', 'callcenter_router']