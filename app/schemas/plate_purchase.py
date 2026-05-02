"""
Pydantic schemas for Plate Purchase API requests and responses.
"""
from datetime import datetime
from typing import Optional, List
from enum import Enum

from pydantic import BaseModel, Field, validator


class FuelType(str, Enum):
    """Fuel type options."""
    PETROL = "petrol"
    DIESEL = "diesel"
    LPG = "lpg"
    HYBRID = "hybrid"


class PlateType(str, Enum):
    """Plate type options."""
    STANDARD = "standard"
    # Can add more plate types in the future


class PersonalInformation(BaseModel):
    """Personal information for plate purchase."""
    last_name: str = Field(..., min_length=2, max_length=100, description="Last name")
    first_name: str = Field(..., min_length=2, max_length=100, description="First name")
    phone_number: str = Field(..., min_length=10, max_length=20, description="Phone number")
    email: str = Field(..., min_length=5, max_length=255, description="Email address")
    id_driver_license: str = Field(..., min_length=5, max_length=100, description="ID/Driver license number")
    address: str = Field(..., min_length=10, max_length=500, description="Full address")
    
    @validator('email')
    def validate_email(cls, v):
        if '@' not in v or '.' not in v:
            raise ValueError('Invalid email format')
        return v.lower()
    
    @validator('phone_number')
    def validate_phone(cls, v):
        # Remove any non-digit characters for validation
        digits_only = ''.join(filter(str.isdigit, v))
        if len(digits_only) < 10:
            raise ValueError('Phone number must have at least 10 digits')
        return v


class VehicleInformation(BaseModel):
    """Vehicle information for plate purchase."""
    chassis_number: str = Field(..., min_length=10, max_length=50, description="Vehicle chassis number")
    type: str = Field(..., min_length=2, max_length=100, description="Vehicle type")
    brand: str = Field(..., min_length=2, max_length=100, description="Vehicle brand")
    registration_number: str = Field(..., min_length=5, max_length=20, description="Registration number")
    fuel: FuelType = Field(..., description="Fuel type")
    vehicle_registration_url: Optional[str] = Field(None, description="URL to vehicle registration document")
    
    @validator('chassis_number')
    def validate_chassis(cls, v):
        if len(v.strip()) < 10:
            raise ValueError('Chassis number must be at least 10 characters')
        return v.strip().upper()
    
    @validator('registration_number')
    def validate_registration(cls, v):
        if len(v.strip()) < 5:
            raise ValueError('Registration number must be at least 5 characters')
        return v.strip().upper()


class PlatePurchaseRequest(BaseModel):
    """Complete plate purchase request."""
    personal_info: PersonalInformation
    vehicle_info: VehicleInformation
    plate_type: PlateType = Field(default=PlateType.STANDARD, description="Type of plate")
    include_smartstick: bool = Field(default=False, description="Include smartstick in purchase")
    
    class Config:
        from_attributes = True


class Pricing(BaseModel):
    """Pricing information."""
    plate_price: int = Field(default=2500, description="Price of the license plate in DZD")
    smartstick_price: int = Field(default=1000, description="Price of smartstick in DZD")
    total_price: int = Field(default=2500, description="Total price in DZD")
    
    @classmethod
    def create_pricing(cls, include_smartstick: bool) -> "Pricing":
        """Create pricing with calculated total."""
        total = 2500  # base plate price
        if include_smartstick:
            total += 1000  # smartstick price
        
        return cls(
            plate_price=2500,
            smartstick_price=1000,
            total_price=total
        )


class PlatePurchaseResponse(BaseModel):
    """Response after successful plate purchase."""
    purchase_id: str = Field(description="Unique purchase identifier")
    car_id: str = Field(description="Created car ID")
    qr_code: str = Field(description="Generated QR code")
    qr_code_image_url: Optional[str] = Field(None, description="URL to QR code image")
    plate_number: str = Field(description="Assigned plate number")
    pricing: Pricing = Field(description="Pricing details")
    purchase_date: datetime = Field(description="Purchase timestamp")
    status: str = Field(default="pending", description="Purchase status")
    
    class Config:
        from_attributes = True


class PlatePurchaseStatus(BaseModel):
    """Status of plate purchase."""
    purchase_id: str
    status: str  # pending, processing, completed, failed
    created_at: datetime
    updated_at: datetime
    notes: Optional[str] = None
    
    class Config:
        from_attributes = True


class PlatePurchaseList(BaseModel):
    """List of plate purchases for a user."""
    purchases: List[PlatePurchaseResponse]
    total: int = Field(description="Total number of purchases")
    page: int = Field(description="Current page number")
    size: int = Field(description="Number of items per page")
    pages: int = Field(description="Total number of pages")


class QRCodeGenerationResponse(BaseModel):
    """Response for QR code generation."""
    qr_code: str = Field(description="Generated QR code data")
    qr_image_base64: str = Field(description="QR code image in base64")
    plate_number: str = Field(description="Associated plate number")
    generated_at: datetime = Field(description="Generation timestamp")
    
    class Config:
        from_attributes = True
