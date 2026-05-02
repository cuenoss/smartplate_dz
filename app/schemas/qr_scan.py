"""
Pydantic schemas for QR Code Scan API responses.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AdminQRScanResponse(BaseModel):
    """Response for admin QR code scan showing user-related info."""
    qr_code: str = Field(description="QR code data")
    plate_number: str = Field(description="License plate number")
    
    # User information (admin view)
    user_info: dict = Field(description="User related information")
    insurance: Optional[str] = Field(None, description="Insurance information")
    controle_technique: Optional[str] = Field(None, description="Technical inspection information")
    vignette: Optional[str] = Field(None, description="Vignette information")
    license_info: Optional[str] = Field(None, description="License information")
    
    # Car basic info
    vehicle_type: str = Field(description="Vehicle type")
    vehicle_brand: str = Field(description="Vehicle brand")
    chassis_number: str = Field(description="Chassis number")
    
    # Metadata
    owner_name: str = Field(description="Vehicle owner name")
    owner_email: str = Field(description="Vehicle owner email")
    owner_phone: str = Field(description="Vehicle owner phone number")
    
    scanned_at: datetime = Field(default_factory=datetime.utcnow, description="Scan timestamp")
    scanner_role: str = Field(default="admin", description="Role of scanner")


class UserQRScanResponse(BaseModel):
    """Response for normal user QR code scan showing car-related info."""
    qr_code: str = Field(description="QR code data")
    plate_number: str = Field(description="License plate number")
    
    # Car information (user view)
    vehicle_type: str = Field(description="Vehicle type")
    vehicle_brand: str = Field(description="Vehicle brand")
    chassis_number: str = Field(description="Chassis number")
    
    # Owner information (limited view)
    owner_name: str = Field(description="Vehicle owner name")
    
    # Registration info
    registration_number: str = Field(description="Registration number")
    fuel_type: str = Field(description="Fuel type")
    
    scanned_at: datetime = Field(default_factory=datetime.utcnow, description="Scan timestamp")
    scanner_role: str = Field(default="user", description="Role of scanner")


class QRScanRequest(BaseModel):
    """Request for QR code scan."""
    qr_code: str = Field(..., description="QR code data to scan")


class QRScanResponse(BaseModel):
    """Generic QR scan response that adapts based on user role."""
    success: bool = Field(description="Scan success status")
    data: dict = Field(description="Scan data (varies by role)")
    message: str = Field(description="Response message")
    scanned_at: datetime = Field(default_factory=datetime.utcnow, description="Scan timestamp")


class QRScanErrorResponse(BaseModel):
    """Error response for QR code scan."""
    success: bool = Field(default=False, description="Scan success status")
    error: str = Field(description="Error message")
    scanned_at: datetime = Field(default_factory=datetime.utcnow, description="Scan timestamp")
