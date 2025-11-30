"""
app/models/__init__.py
Export de tous les modèles
"""

from prisma.models import (
    User,
    Site,
    Activity,
    Reservation,
    Slot,
    Payment,
    ClientProfile,
    VisitHistory,
    Multimedia,
    LoyaltyProfile,
    LoyaltyTransaction,
    Reward,
    Voucher,
    Review,
    Notification,
    CallbackRequest,
    Complaint,
    SupportTicket,
    Conversation,
    Analytics
)

__all__ = [
    "User",
    "Site",
    "Activity",
    "Reservation",
    "Slot",
    "Payment",
    "ClientProfile",
    "VisitHistory",
    "Multimedia",
    "LoyaltyProfile",
    "LoyaltyTransaction",
    "Reward",
    "Voucher",
    "Review",
    "Notification",
    "CallbackRequest",
    "Complaint",
    "SupportTicket",
    "Conversation",
    "Analytics"
]