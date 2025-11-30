"""
app/schemas/__init__.py
Export de tous les schémas Pydantic
"""

# User schemas
from app.schemas.user import (
    UserRole,
    OAuthProvider,
    UserBase,
    UserCreate,
    UserUpdate,
    UserResponse,
    Token,
    TokenRefresh,
    TokenPayload,
    PasswordResetRequest,
    PasswordReset,
    PasswordChange
)

# Site schemas
from app.schemas.site import (
    SiteCategory,
    LocationCoordinates,
    OpeningHours,
    SiteResponse,
    SiteDetailResponse,
    SiteListResponse,
    SiteSearchFilters,
    TimeSlot,
    SiteAvailability,
    SpecialDate,
    SiteSchedule,
    WeatherForecast,
    SiteWeather,
    PricingDetail,
    SitePricing
)

# Reservation schemas
from app.schemas.reservation import (
    ReservationStatus,
    ReservationCreate,
    ReservationUpdate,
    ReservationResponse,
    ReservationDetailResponse,
    ReservationListResponse,
    QRCodeVerification,
    QRCodeVerificationResponse,
    CancellationResponse,
    ModificationEligibility,
    CancellationEligibility,
    ReservationStatistics
)

# Payment schemas
from app.schemas.payment import (
    PaymentMethod,
    PaymentProvider,
    PaymentStatus,
    RefundStatus,
    PaymentInitiate,
    PaymentResponse,
    PaymentDetailResponse,
    PaymentListResponse,
    RefundRequest,
    RefundResponse,
    RefundStatusResponse,
    PaymentMethodInfo,
    PaymentStatistics,
    SavedPaymentMethod
)

# Activity schemas
from app.schemas.activity import (
    Difficulty,
    ActivityCategory,
    ActivityResponse,
    ActivityDetailResponse,
    ActivityListResponse,
    ActivityAvailability,
    ActivityBooking,
    ActivityRequirements
)

# Client schemas
from app.schemas.client import (
    ClientProfileUpdate,
    ClientProfileResponse,
    NotificationSettings,
    ClientPreferences,
    VisitHistoryItem,
    VisitHistoryResponse,
    ClientStatistics,
    ClientDashboard
)

# Multimedia schemas
from app.schemas.multimedia import (
    MediaType,
    Photo360Response,
    VideoResponse,
    AudioGuideResponse,
    InteractiveMapResponse,
    GalleryResponse
)

# Loyalty schemas
from app.schemas.loyalty import (
    LoyaltyLevel,
    TransactionType,
    RewardCategory,
    VoucherStatus,
    LoyaltyProfileResponse,
    PointsTransaction,
    PointsHistoryResponse,
    RewardResponse,
    RewardListResponse,
    RedeemRewardRequest,
    VoucherResponse,
    BadgeResponse
)

# Notification schemas
from app.schemas.notification import (
    NotificationType,
    NotificationChannel,
    NotificationResponse,
    NotificationListResponse,
    NotificationPreferences,
    PushSubscription,
    UnreadCountResponse
)

# Call center schemas
from app.schemas.call_center import (
    CallbackStatus,
    ComplaintCategory,
    Priority,
    ComplaintStatus,
    CallbackRequestCreate,
    CallbackRequestResponse,
    ComplaintCreate,
    ComplaintResponse,
    ComplaintListResponse,
    SupportTicketCreate,
    SupportTicketResponse,
    CallHistoryItem,
    CallHistoryResponse
)

# Chatbot schemas
from app.schemas.chatbot import (
    ConversationStatus,
    ChatMessage,
    ChatResponse,
    ConversationResponse,
    ConversationListResponse,
    ChatIntent,
    QuickReply
)

# Analytics schemas
from app.schemas.analytics import (
    ClientDashboardResponse,
    RecommendationResponse,
    ReviewCreate,
    ReviewResponse,
    ReviewListResponse,
    SiteStatisticsResponse,
    UserInsightsResponse
)

__all__ = [
    # User
    "UserRole", "OAuthProvider", "UserBase", "UserCreate", "UserUpdate",
    "UserResponse", "Token", "TokenRefresh", "TokenPayload",
    "PasswordResetRequest", "PasswordReset", "PasswordChange",

    # Site
    "SiteCategory", "LocationCoordinates", "OpeningHours",
    "SiteResponse", "SiteDetailResponse", "SiteListResponse",
    "SiteSearchFilters", "TimeSlot", "SiteAvailability",
    "SpecialDate", "SiteSchedule", "WeatherForecast", "SiteWeather",
    "PricingDetail", "SitePricing",

    # Reservation
    "ReservationStatus", "ReservationCreate", "ReservationUpdate",
    "ReservationResponse", "ReservationDetailResponse", "ReservationListResponse",
    "QRCodeVerification", "QRCodeVerificationResponse", "CancellationResponse",
    "ModificationEligibility", "CancellationEligibility", "ReservationStatistics",

    # Payment
    "PaymentMethod", "PaymentProvider", "PaymentStatus", "RefundStatus",
    "PaymentInitiate", "PaymentResponse", "PaymentDetailResponse",
    "PaymentListResponse", "RefundRequest", "RefundResponse",
    "RefundStatusResponse", "PaymentMethodInfo", "PaymentStatistics",
    "SavedPaymentMethod",

    # Activity
    "Difficulty", "ActivityCategory", "ActivityResponse",
    "ActivityDetailResponse", "ActivityListResponse", "ActivityAvailability",
    "ActivityBooking", "ActivityRequirements",

    # Client
    "ClientProfileUpdate", "ClientProfileResponse", "NotificationSettings",
    "ClientPreferences", "VisitHistoryItem", "VisitHistoryResponse",
    "ClientStatistics", "ClientDashboard",

    # Multimedia
    "MediaType", "Photo360Response", "VideoResponse",
    "AudioGuideResponse", "InteractiveMapResponse", "GalleryResponse",

    # Loyalty
    "LoyaltyLevel", "TransactionType", "RewardCategory", "VoucherStatus",
    "LoyaltyProfileResponse", "PointsTransaction", "PointsHistoryResponse",
    "RewardResponse", "RewardListResponse", "RedeemRewardRequest",
    "VoucherResponse", "BadgeResponse",

    # Notification
    "NotificationType", "NotificationChannel", "NotificationResponse",
    "NotificationListResponse", "NotificationPreferences", "PushSubscription",
    "UnreadCountResponse",

    # Call Center
    "CallbackStatus", "ComplaintCategory", "Priority", "ComplaintStatus",
    "CallbackRequestCreate", "CallbackRequestResponse", "ComplaintCreate",
    "ComplaintResponse", "ComplaintListResponse", "SupportTicketCreate",
    "SupportTicketResponse", "CallHistoryItem", "CallHistoryResponse",

    # Chatbot
    "ConversationStatus", "ChatMessage", "ChatResponse",
    "ConversationResponse", "ConversationListResponse",
    "ChatIntent", "QuickReply",

    # Analytics
    "ClientDashboardResponse", "RecommendationResponse", "ReviewCreate",
    "ReviewResponse", "ReviewListResponse", "SiteStatisticsResponse",
    "UserInsightsResponse"
]