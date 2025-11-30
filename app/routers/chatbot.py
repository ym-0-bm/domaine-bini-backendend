# app/routers/chatbot.py - Router pour le chatbot IA
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import Optional, List

from app.schemas.chatbot import (
    ChatMessage,
    ChatResponse,
    ConversationResponse,
    ConversationListResponse,
    ChatIntent,
    QuickReply
)
from app.services.chatbot_service import ChatbotService
from app.core.dependencies import get_current_user, get_current_user_optional

router = APIRouter(prefix="/chatbot", tags=["Chatbot IA"])


@router.post("/message", response_model=ChatResponse)
async def send_message(
        message: ChatMessage,
        current_user: Optional[dict] = Depends(get_current_user_optional),
        chatbot_service: ChatbotService = Depends()
):
    """
    Envoyer un message au chatbot

    - **message**: Message texte
    - **conversation_id**: ID de conversation (optionnel pour nouvelle conversation)
    - **context**: Contexte additionnel (réservation, site, etc.)

    Le chatbot peut:
    - Répondre aux questions fréquentes
    - Guider dans les réservations
    - Fournir des informations sur les sites
    - Suggérer des activités
    - Aider à la navigation
    - Gérer des demandes simples

    Taux de résolution: ~90% des demandes standards
    """
    try:
        response = await chatbot_service.process_message(
            message=message.message,
            conversation_id=message.conversation_id,
            user_id=current_user.get("id") if current_user else None,
            context=message.context
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/conversations", response_model=ConversationListResponse)
async def get_my_conversations(
        page: int = Query(1, ge=1),
        limit: int = Query(10, ge=1, le=50),
        current_user: dict = Depends(get_current_user),
        chatbot_service: ChatbotService = Depends()
):
    """
    Récupérer mes conversations avec le chatbot

    Liste toutes les conversations passées avec:
    - Dernier message
    - Date
    - Statut (active, resolved)
    - Nombre de messages
    """
    conversations = await chatbot_service.get_user_conversations(
        user_id=current_user["id"],
        page=page,
        limit=limit
    )

    return conversations


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
        conversation_id: str,
        current_user: dict = Depends(get_current_user),
        chatbot_service: ChatbotService = Depends()
):
    """
    Récupérer une conversation complète

    Inclut:
    - Tous les messages
    - Métadonnées
    - Actions effectuées
    - Résolution
    """
    conversation = await chatbot_service.get_conversation(
        conversation_id=conversation_id,
        user_id=current_user["id"]
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation non trouvée"
        )

    return conversation


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
        conversation_id: str,
        current_user: dict = Depends(get_current_user),
        chatbot_service: ChatbotService = Depends()
):
    """
    Supprimer une conversation
    """
    try:
        await chatbot_service.delete_conversation(
            conversation_id=conversation_id,
            user_id=current_user["id"]
        )
        return {"message": "Conversation supprimée"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/conversations/{conversation_id}/close")
async def close_conversation(
        conversation_id: str,
        current_user: dict = Depends(get_current_user),
        chatbot_service: ChatbotService = Depends()
):
    """
    Clôturer une conversation

    Marque la conversation comme résolue
    """
    try:
        await chatbot_service.close_conversation(
            conversation_id=conversation_id,
            user_id=current_user["id"]
        )
        return {"message": "Conversation clôturée"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/feedback")
async def submit_feedback(
        conversation_id: str = Query(...),
        helpful: bool = Query(..., description="Cette réponse était-elle utile?"),
        rating: Optional[int] = Query(None, ge=1, le=5, description="Note de 1 à 5"),
        comment: Optional[str] = Query(None),
        current_user: Optional[dict] = Depends(get_current_user_optional),
        chatbot_service: ChatbotService = Depends()
):
    """
    Donner un feedback sur une conversation

    - **helpful**: Oui/Non
    - **rating**: Note de 1 à 5 (optionnel)
    - **comment**: Commentaire (optionnel)

    Aide à améliorer le chatbot
    """
    await chatbot_service.submit_feedback(
        conversation_id=conversation_id,
        user_id=current_user.get("id") if current_user else None,
        is_helpful=helpful,
        rating=rating,
        comment=comment
    )

    return {"message": "Merci pour votre retour"}


@router.get("/intents")
async def get_available_intents(
        chatbot_service: ChatbotService = Depends()
):
    """
    Récupérer les intentions disponibles du chatbot

    Liste les capacités du chatbot:
    - Réservation
    - Information sur les sites
    - Gestion du compte
    - Support
    - Recommandations
    - etc.
    """
    intents = await chatbot_service.get_available_intents()

    return {
        "intents": intents,
        "total": len(intents)
    }


@router.get("/quick-replies")
async def get_quick_replies(
        context: Optional[str] = Query(None, description="Contexte actuel"),
        current_user: Optional[dict] = Depends(get_current_user_optional),
        chatbot_service: ChatbotService = Depends()
):
    """
    Récupérer les réponses rapides suggérées

    - **context**: Contexte (booking, account, site_info, etc.)

    Retourne des suggestions de questions/actions contextuelles
    """
    quick_replies = await chatbot_service.get_quick_replies(
        context=context,
        user_id=current_user.get("id") if current_user else None
    )

    return {
        "quick_replies": quick_replies,
        "total": len(quick_replies)
    }


@router.post("/typing")
async def send_typing_indicator(
        conversation_id: str = Query(...),
        chatbot_service: ChatbotService = Depends()
):
    """
    Envoyer un indicateur de saisie

    Pour une meilleure expérience utilisateur
    """
    await chatbot_service.send_typing_indicator(
        conversation_id=conversation_id
    )

    return {"status": "typing"}


@router.post("/escalate")
async def escalate_to_human(
        conversation_id: str = Query(...),
        reason: Optional[str] = Query(None),
        current_user: dict = Depends(get_current_user),
        chatbot_service: ChatbotService = Depends()
):
    """
    Transférer vers un agent humain

    - **reason**: Raison du transfert (optionnel)

    Quand le chatbot ne peut pas résoudre le problème
    """
    try:
        result = await chatbot_service.escalate_to_human(
            conversation_id=conversation_id,
            user_id=current_user["id"],
            reason=reason
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/suggestions")
async def get_suggestions(
        query: str = Query(..., min_length=2, description="Début de la question"),
        limit: int = Query(5, ge=1, le=10),
        chatbot_service: ChatbotService = Depends()
):
    """
    Obtenir des suggestions de questions

    - **query**: Début de la question tapée

    Autocomplétion pour aider l'utilisateur
    """
    suggestions = await chatbot_service.get_question_suggestions(
        query=query,
        limit=limit
    )

    return {
        "suggestions": suggestions,
        "total": len(suggestions)
    }


@router.post("/train-custom")
async def train_custom_response(
        question: str = Query(..., description="Question"),
        answer: str = Query(..., description="Réponse souhaitée"),
        current_user: dict = Depends(get_current_user),
        chatbot_service: ChatbotService = Depends()
):
    """
    Proposer une amélioration du chatbot

    Les utilisateurs peuvent suggérer des questions/réponses
    qui seront examinées pour améliorer le chatbot
    """
    await chatbot_service.submit_training_suggestion(
        user_id=current_user["id"],
        question=question,
        suggested_answer=answer
    )

    return {
        "message": "Merci pour votre suggestion. Elle sera examinée par notre équipe."
    }


@router.get("/popular-questions")
async def get_popular_questions(
        category: Optional[str] = Query(None, description="Catégorie"),
        limit: int = Query(10, ge=1, le=20),
        chatbot_service: ChatbotService = Depends()
):
    """
    Récupérer les questions les plus populaires

    - **category**: Filtrer par catégorie

    Questions fréquemment posées au chatbot
    """
    questions = await chatbot_service.get_popular_questions(
        category=category,
        limit=limit
    )

    return {
        "questions": questions,
        "total": len(questions)
    }


@router.post("/voice/message")
async def process_voice_message(
        audio_data: str = Query(..., description="Audio encodé en base64"),
        conversation_id: Optional[str] = Query(None),
        current_user: Optional[dict] = Depends(get_current_user_optional),
        chatbot_service: ChatbotService = Depends()
):
    """
    Traiter un message vocal

    - **audio_data**: Audio encodé en base64
    - **conversation_id**: ID de conversation (optionnel)

    Le chatbot convertit l'audio en texte et répond
    """
    try:
        response = await chatbot_service.process_voice_message(
            audio_base64=audio_data,
            conversation_id=conversation_id,
            user_id=current_user.get("id") if current_user else None
        )
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/statistics")
async def get_chatbot_statistics(
        current_user: dict = Depends(get_current_user),
        chatbot_service: ChatbotService = Depends()
):
    """
    Statistiques de mes interactions avec le chatbot

    - Nombre de conversations
    - Questions résolues
    - Temps de réponse moyen
    - Satisfaction
    """
    stats = await chatbot_service.get_user_statistics(
        user_id=current_user["id"]
    )

    return stats


@router.get("/language")
async def get_supported_languages(
        chatbot_service: ChatbotService = Depends()
):
    """
    Récupérer les langues supportées par le chatbot
    """
    languages = await chatbot_service.get_supported_languages()

    return {
        "languages": languages,
        "total": len(languages)
    }


@router.post("/language/set")
async def set_chatbot_language(
        language: str = Query(..., description="Code langue: fr, en, es"),
        conversation_id: str = Query(...),
        chatbot_service: ChatbotService = Depends()
):
    """
    Définir la langue pour une conversation

    - **language**: fr, en, es
    """
    try:
        await chatbot_service.set_conversation_language(
            conversation_id=conversation_id,
            language=language
        )
        return {"message": f"Langue définie sur {language}"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )