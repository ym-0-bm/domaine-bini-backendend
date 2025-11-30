"""
app/schemas/site.py
Schémas Pydantic pour les sites touristiques
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict
from datetime import datetime, date, time


# Enums
class SiteCategory(str):
    NATURE = "nature"
    CULTURE = "culture"
    ADVENTURE = "adventure"
    RELAXATION = "relaxation"


# Base schemas
class LocationCoordinates(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class OpeningHours(BaseModel):
    monday: Optional[str] = None
    tuesday: Optional[str] = None
    wednesday: Optional[str] = None
    thursday: Optional[str] = None
    friday: Optional[str] = None
    saturday: Optional[str] = None
    sunday: Optional[str] = None


# Response schemas
class SiteResponse(BaseModel):
    id: str
    name: str
    slug: str
    shortDescription: str = Field(..., alias="short_description")
    region: str
    category: List[str]
    latitude: float
    longitude: float
    basePrice: int = Field(..., alias="base_price")
    rating: float
    reviewCount: int = Field(..., alias="review_count")
    featuredImage: str = Field(..., alias="featured_image")
    isFeatured: bool = Field(..., alias="is_featured")
    isActive: bool = Field(..., alias="is_active")

    class Config:
        populate_by_name = True
        from_attributes = True


class SiteDetailResponse(SiteResponse):
    description: str
    address: str
    capacity: int
    images: List[str]
    amenities: List[str]
    openingHours: Dict = Field(..., alias="opening_hours")
    specialDates: Optional[Dict] = Field(None, alias="special_dates")
    activities: Optional[List[Dict]] = []
    multimedia: Optional[List[Dict]] = []
    reviews: Optional[List[Dict]] = []
    createdAt: datetime = Field(..., alias="created_at")
    updatedAt: datetime = Field(..., alias="updated_at")


class SiteListResponse(BaseModel):
    sites: List[SiteResponse]
    total: int
    page: int
    limit: int
    totalPages: int = Field(..., alias="total_pages")

    class Config:
        populate_by_name = True


# Search and filter schemas
class SiteSearchFilters(BaseModel):
    region: Optional[str] = None
    type: Optional[str] = None
    minRating: Optional[float] = Field(None, ge=0, le=5, alias="min_rating")
    sortBy: Optional[str] = Field("name", alias="sort_by")

    class Config:
        populate_by_name = True


# Availability schemas
class TimeSlot(BaseModel):
    id: str
    startTime: str = Field(..., alias="start_time")
    endTime: str = Field(..., alias="end_time")
    availableSlots: int = Field(..., alias="available_slots")
    totalCapacity: int = Field(..., alias="total_capacity")

    class Config:
        populate_by_name = True


class SiteAvailability(BaseModel):
    siteId: str = Field(..., alias="site_id")
    date: date
    availableSlots: List[TimeSlot] = Field(..., alias="available_slots")
    totalCapacity: int = Field(..., alias="total_capacity")
    remainingCapacity: int = Field(..., alias="remaining_capacity")

    class Config:
        populate_by_name = True


# Schedule schemas
class SpecialDate(BaseModel):
    date: date
    reason: str
    isOpen: bool = Field(..., alias="is_open")
    specialHours: Optional[str] = Field(None, alias="special_hours")

    class Config:
        populate_by_name = True


class SiteSchedule(BaseModel):
    siteId: str = Field(..., alias="site_id")
    openingHours: Dict = Field(..., alias="opening_hours")
    specialDates: List[SpecialDate] = Field(..., alias="special_dates")
    closures: List[date]

    class Config:
        populate_by_name = True


# Weather schema
class WeatherForecast(BaseModel):
    date: date
    temperature: float
    condition: str
    humidity: int
    precipitation: int


class SiteWeather(BaseModel):
    siteId: str = Field(..., alias="site_id")
    forecast: List[WeatherForecast]

    class Config:
        populate_by_name = True


# Pricing schema
class PricingDetail(BaseModel):
    category: str
    price: int
    description: Optional[str] = None


class SitePricing(BaseModel):
    basePrice: int = Field(..., alias="base_price")
    details: List[PricingDetail]
    discounts: Optional[List[Dict]] = []

    class Config:
        populate_by_name = True