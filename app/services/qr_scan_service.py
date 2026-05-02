"""
Service for QR Code scanning operations with role-based data access.
"""
from datetime import datetime
from typing import Optional, Union

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.car_repo import CarRepository
from app.db.repositories.user_repo import UserRepository
from app.models.user import User, UserRole
from app.schemas.qr_scan import AdminQRScanResponse, UserQRScanResponse


class QRScanService:
    """Service for QR Code scanning operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.car_repo = CarRepository(db)
        self.user_repo = UserRepository(db)
    
    async def scan_qr_code(self, qr_code: str, scanner_user: User) -> Union[AdminQRScanResponse, UserQRScanResponse]:
        """Scan QR code and return role-based information."""
        
        # Validate QR code format
        if not self._validate_qr_format(qr_code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid QR code format"
            )
        
        # Extract plate number from QR code
        plate_number = self._extract_plate_from_qr(qr_code)
        
        # Find car by plate number
        car = await self.car_repo.get_by_plate_number(plate_number)
        if not car:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehicle not found for this QR code"
            )
        
        # Get user information
        user = await self.user_repo.get_by_id(car.user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehicle owner not found"
            )
        
        # Return role-based response
        user_role = scanner_user.role.value if hasattr(scanner_user.role, 'value') else str(scanner_user.role)
        if user_role == UserRole.ADMIN.value or user_role == "admin":
            return await self._create_admin_response(car, user, qr_code)
        else:
            return await self._create_user_response(car, user, qr_code)
    
    def _validate_qr_format(self, qr_code: str) -> bool:
        """Validate QR code format."""
        if not qr_code.startswith("QR-"):
            return False
        
        parts = qr_code.split("-")
        if len(parts) != 3:
            return False
        
        plate_number = parts[1]
        car_id_prefix = parts[2]
        
        # Basic validation
        if not plate_number or not car_id_prefix:
            return False
        
        return True
    
    def _extract_plate_from_qr(self, qr_code: str) -> str:
        """Extract plate number from QR code."""
        parts = qr_code.split("-")
        return parts[1] if len(parts) >= 2 else ""
    
    async def _create_admin_response(self, car, user, qr_code: str) -> AdminQRScanResponse:
        """Create admin response with user-related information."""
        
        return AdminQRScanResponse(
            qr_code=qr_code,
            plate_number=car.plate_number,
            
            # User information (admin view)
            user_info={
                "user_id": user.id,
                "full_name": user.full_name,
                "email": user.email,
                "phone": user.phone,
                "role": user.role.value if hasattr(user.role, 'value') else str(user.role),
                "is_verified": user.is_verified,
                "created_at": user.created_at
            },
            insurance=user.license_url,  # Using license_url as insurance placeholder
            controle_technique="Valid until 2025-12-31",  # Placeholder
            vignette="Valid until 2025-12-31",  # Placeholder
            license_info=user.license_url,
            
            # Car basic info
            vehicle_type=car.vehicle_type,
            vehicle_brand=car.vehicle_brand,
            chassis_number=car.chassis_number,
            
            # Owner info
            owner_name=user.full_name,
            owner_email=user.email,
            owner_phone=user.phone,
            
            scanner_role="admin"
        )
    
    async def _create_user_response(self, car, user, qr_code: str) -> UserQRScanResponse:
        """Create user response with car-related information."""
        
        return UserQRScanResponse(
            qr_code=qr_code,
            plate_number=car.plate_number,
            
            # Car information (user view)
            vehicle_type=car.vehicle_type,
            vehicle_brand=car.vehicle_brand,
            chassis_number=car.chassis_number,
            
            # Owner information (limited view)
            owner_name=user.full_name,
            
            # Registration info
            registration_number=car.registration_number,
            fuel_type=car.fuel_type,
            
            scanner_role="user"
        )
    
    async def get_qr_info(self, qr_code: str) -> dict:
        """Get basic QR code information without role restrictions."""
        
        # Validate QR code format
        if not self._validate_qr_format(qr_code):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid QR code format"
            )
        
        # Extract plate number
        plate_number = self._extract_plate_from_qr(qr_code)
        
        # Find car
        car = await self.car_repo.get_by_plate_number(plate_number)
        if not car:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vehicle not found for this QR code"
            )
        
        return {
            "qr_code": qr_code,
            "plate_number": car.plate_number,
            "vehicle_type": car.vehicle_type,
            "vehicle_brand": car.vehicle_brand,
            "is_valid": True,
            "scanned_at": datetime.utcnow()
        }
