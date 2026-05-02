"""
Pydantic schemas for Car API requests and responses.
"""
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field, validator

from app.models.car import Car


class CarBase(BaseModel):
    """Base schema for Car with common fields."""
    plate_number: str = Field(..., min_length=5, max_length=20, description="License plate number")
    plate_photo_url: Optional[str] = Field(None, description="URL to plate photo")
    assurance_paper_url: Optional[str] = Field(None, description="URL to assurance paper")
    license_url: Optional[str] = Field(None, description="URL to driver license")
    status: str = Field(default="active", description="Car status")
    
    @validator('status')
    def validate_status(cls, v):
        allowed_statuses = ["active", "not_active"]
        if v not in allowed_statuses:
            raise ValueError(f"Status must be one of: {', '.join(allowed_statuses)}")
        return v
    
    @validator('plate_number')
    def validate_plate_number(cls, v):
        # Basic plate number validation - can be customized based on country requirements
        if len(v.strip()) < 5:
            raise ValueError("Plate number must be at least 5 characters")
        return v.strip().upper()


class CarCreate(CarBase):
    """Schema for creating a new car (user_id auto-populated from current user)."""
    
    class Config:
        from_attributes = True


class CarUpdate(BaseModel):
    """Schema for updating a car (all fields optional)."""
    plate_photo_url: Optional[str] = Field(None, description="URL to plate photo")
    assurance_paper_url: Optional[str] = Field(None, description="URL to assurance paper")
    license_url: Optional[str] = Field(None, description="URL to driver license")
    status: Optional[str] = Field(None, description="Car status")
    
    @validator('status')
    def validate_status(cls, v):
        if v is not None:
            allowed_statuses = ["active", "not_active"]
            if v not in allowed_statuses:
                raise ValueError(f"Status must be one of: {', '.join(allowed_statuses)}")
        return v


class CarResponse(CarBase):
    """Schema for car response."""
    id: str
    user_id: str
    qr_code: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    # Computed properties
    ownership_duration_days: int = Field(description="Ownership duration in days")
    
    class Config:
        from_attributes = True


class CarList(BaseModel):
    """Schema for paginated car list response."""
    cars: List[CarResponse]
    total: int = Field(description="Total number of cars")
    page: int = Field(description="Current page number")
    size: int = Field(description="Number of items per page")
    pages: int = Field(description="Total number of pages")


class CarSearch(BaseModel):
    """Schema for car search parameters."""
    query: Optional[str] = Field(None, description="Search query")
    plate_number: Optional[str] = Field(None, description="Filter by plate number")
    status: Optional[str] = Field(None, description="Filter by status")
    has_complete_documents: Optional[bool] = Field(None, description="Filter by document completion")
    is_complete_profile: Optional[bool] = Field(None, description="Filter by profile completion")
    date_from: Optional[datetime] = Field(None, description="Filter cars from this date")
    date_to: Optional[datetime] = Field(None, description="Filter cars to this date")
    is_active: Optional[bool] = Field(None, description="Filter by active status")


class CarStats(BaseModel):
    """Schema for car statistics."""
    total_cars: int


class DashboardData(BaseModel):
    """Schema for car dashboard data."""
    stats: CarStats
    recent_cars: List[CarResponse]
    my_cars: List[CarResponse]  # Cars owned by current user


class QRCodeResponse(BaseModel):
    """Schema for QR code response."""
    qr_code: str = Field(description="QR code data/URL")
    plate_number: str = Field(description="Associated plate number")
    generated_at: datetime = Field(description="QR code generation timestamp")
    
    class Config:
        from_attributes = True


class DocumentUploadResponse(BaseModel):
    """Schema for document upload response."""
    car_id: str
    document_type: str = Field(description="Type of document uploaded")
    document_url: str = Field(description="URL to uploaded document")
    upload_timestamp: datetime = Field(description="Document upload timestamp")
    message: str = Field(description="Upload confirmation message")
    
    class Config:
        from_attributes = True
