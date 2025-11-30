"""
app/schemas/chatbot.py
Schémas Pydantic pour le chatbot IA
"""


class ConversationStatus(str, Enum):
    ACTIVE = "ACTIVE"
    RESOLVED = "RESOLVED"
    ESCALATED = "ESCALATED"
    CLOSED = "CLOSED"


# Chat Message
class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=1000)
    conversationId: Optional[str] = Field(None, alias="conversation_id")
    context: Optional[dict] = None

    class Config:
        populate_by_name = True


class ChatResponse(BaseModel):
    response: str
    conversationId: str = Field(..., alias="conversation_id")
    suggestions: List[str] = []
    actions: List[dict] = []
    intent: Optional[str] = None
    confidence: Optional[float] = None

    class Config:
        populate_by_name = True


# Conversation
class ConversationResponse(BaseModel):
    id: str
    sessionId: str = Field(..., alias="session_id")
    status: ConversationStatus
    language: str
    messages: List[dict]
    createdAt: datetime = Field(..., alias="created_at")
    updatedAt: datetime = Field(..., alias="updated_at")

    class Config:
        populate_by_name = True
        from_attributes = True


class ConversationListResponse(BaseModel):
    conversations: List[ConversationResponse]
    total: int
    page: int
    limit: int

    class Config:
        populate_by_name = True


# Intent & Quick Replies
class ChatIntent(BaseModel):
    name: str
    description: str
    examples: List[str]


class QuickReply(BaseModel):
    text: str
    action: Optional[str] = None
    payload: Optional[dict] = None
