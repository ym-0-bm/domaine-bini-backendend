"""
app/schemas/call_center.py
Schémas Pydantic pour le centre d'appels
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class CallbackStatus(str, Enum):
    PENDING = "PENDING"
    SCHEDULED = "SCHEDULED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


class ComplaintCategory(str, Enum):
    SERVICE = "SERVICE"
    QUALITY = "QUALITY"
    PAYMENT = "PAYMENT"
    BOOKING = "BOOKING"
    OTHER = "OTHER"


class Priority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"


class ComplaintStatus(str, Enum):
    OPEN = "OPEN"
    IN_PROGRESS = "IN_PROGRESS"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


# Callback Request
class CallbackRequestCreate(BaseModel):
    phone: str = Field(..., pattern=r"^\+?[1-9]\d{1,14}$")
    subject: str = Field(..., min_length=5, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    preferredTime: Optional[datetime] = Field(None, alias="preferred_time")

    class Config:
        populate_by_name = True


class CallbackRequestResponse(BaseModel):
    id: str
    requestId: str = Field(..., alias="request_id")
    phone: str
    subject: str
    status: CallbackStatus
    createdAt: datetime = Field(..., alias="created_at")

    class Config:
        populate_by_name = True
        from_attributes = True


# Complaint
class ComplaintCreate(BaseModel):
    reservationId: Optional[str] = Field(None, alias="reservation_id")
    subject: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=20, max_length=2000)
    category: ComplaintCategory
    priority: Priority = Priority.MEDIUM

    class Config:
        populate_by_name = True


class ComplaintResponse(BaseModel):
    id: str
    ticketNumber: str = Field(..., alias="ticket_number")
    subject: str
    category: ComplaintCategory
    priority: Priority
    status: ComplaintStatus
    createdAt: datetime = Field(..., alias="created_at")

    class Config:
        populate_by_name = True
        from_attributes = True


class ComplaintListResponse(BaseModel):
    complaints: List[ComplaintResponse]
    total: int
    page: int
    limit: int

    class Config:
        populate_by_name = True


# Support Ticket
class SupportTicketCreate(BaseModel):
    subject: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=20, max_length=2000)
    category: str
    priority: Priority = Priority.MEDIUM


class SupportTicketResponse(BaseModel):
    id: str
    ticketNumber: str = Field(..., alias="ticket_number")
    subject: str
    category: str
    priority: Priority
    status: str
    createdAt: datetime = Field(..., alias="created_at")

    class Config:
        populate_by_name = True
        from_attributes = True


# Call History
class CallHistoryItem(BaseModel):
    id: str
    date: datetime
    duration: int  # seconds
    agent: Optional[str] = None
    subject: str
    notes: Optional[str] = None

    class Config:
        from_attributes = True


class CallHistoryResponse(BaseModel):
    calls: List[CallHistoryItem]
    total: int
    page: int
    limit: int

    class Config:
        populate_by_name = True
