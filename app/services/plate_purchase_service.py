"""
Service for Plate Purchase business operations.
"""
from datetime import datetime
from typing import Optional
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.car_repo import CarRepository
from app.db.repositories.user_repo import UserRepository
from app.schemas.plate_purchase import (
    PlatePurchaseRequest,
    PlatePurchaseResponse,
    Pricing,
    QRCodeGenerationResponse
)
from app.services.qr_service import QRCodeService
from app.models.car import Car


class PlatePurchaseService:
    """Service for Plate Purchase business operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.car_repo = CarRepository(db)
        self.user_repo = UserRepository(db)
        self.qr_service = QRCodeService()
    
    async def purchase_plate(self, purchase_data: PlatePurchaseRequest, user_id: str) -> PlatePurchaseResponse:
        """Process a plate purchase request."""
        # Check if registration number already exists
        existing_car = await self.car_repo.get_by_plate_number(purchase_data.vehicle_info.registration_number)
        if existing_car:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Registration number {purchase_data.vehicle_info.registration_number} already exists"
            )
        
        # Check if chassis number already exists
        existing_chassis = await self._get_car_by_chassis_number(purchase_data.vehicle_info.chassis_number)
        if existing_chassis:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Chassis number {purchase_data.vehicle_info.chassis_number} already exists"
            )
        
        # Calculate pricing
        pricing = Pricing.create_pricing(purchase_data.include_smartstick)
        total_price = pricing.total_price
        
        # Generate unique plate number (could be based on existing logic or new algorithm)
        plate_number = await self._generate_plate_number(purchase_data)
        
        # Create car record with all purchase information
        car_data = {
            'user_id': user_id,
            'plate_number': plate_number,
            'chassis_number': purchase_data.vehicle_info.chassis_number,
            'vehicle_type': purchase_data.vehicle_info.type,
            'vehicle_brand': purchase_data.vehicle_info.brand,
            'registration_number': purchase_data.vehicle_info.registration_number,
            'fuel_type': purchase_data.vehicle_info.fuel.value,
            'vehicle_registration_url': purchase_data.vehicle_info.vehicle_registration_url,
            'include_smartstick': purchase_data.include_smartstick,
            'purchase_price': total_price,
            'status': 'pending'  # Will be updated after QR generation
        }
        
        # Update user license URL if provided in personal info
        if purchase_data.personal_info.id_driver_license:
            await self.user_repo.update_license_url(user_id, purchase_data.personal_info.id_driver_license)
        
        # Create car record (this will generate QR code)
        car = await self.car_repo.create(car_data)
        
        # Generate QR code image
        qr_image_data = self.qr_service.generate_plate_qr_code(plate_number, car.id)
        
        # Update car status to active
        car.status = 'active'
        await self.db.flush()
        
        # Create response
        response = PlatePurchaseResponse(
            purchase_id=str(uuid4()),
            car_id=car.id,
            qr_code=car.qr_code,
            qr_code_image_url=qr_image_data.get('qr_image_base64'),
            plate_number=car.plate_number,
            pricing=pricing,
            purchase_date=car.purchase_date,
            status=car.status
        )
        
        return response
    
    async def _generate_plate_number(self, purchase_data: PlatePurchaseRequest) -> str:
        """Generate a unique plate number based on purchase data."""
        # For now, use the registration number as the plate number
        # In a real system, this might follow a specific format or algorithm
        return purchase_data.vehicle_info.registration_number.upper()
    
    async def _get_car_by_chassis_number(self, chassis_number: str) -> Optional[Car]:
        """Get a car by chassis number."""
        from sqlalchemy import select
        stmt = select(Car).where(Car.chassis_number == chassis_number.upper())
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def generate_qr_code_image(self, car_id: str, user_id: Optional[str] = None) -> QRCodeGenerationResponse:
        """Generate QR code image for a specific car."""
        car = await self.car_repo.get_by_id(car_id)
        if not car:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Car not found"
            )
        
        # Check user access if user_id is provided
        if user_id and car.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        # Generate QR code image
        qr_package = self.qr_service.generate_plate_qr_code(car.plate_number, car.id)
        
        return QRCodeGenerationResponse(
            qr_code=car.qr_code,
            qr_image_base64=qr_package["qr_image_base64"],
            plate_number=car.plate_number,
            generated_at=datetime.utcnow()
        )
    
    async def get_user_purchases(self, user_id: str, page: int = 1, size: int = 50) -> dict:
        """Get all plate purchases for a user."""
        skip = (page - 1) * size
        
        # Get user's cars (purchases)
        cars = await self.car_repo.get_all(
            skip=skip,
            limit=size,
            user_id=user_id
        )
        
        # Get total count
        total = await self.car_repo.count(user_id=user_id)
        
        # Convert to purchase responses
        purchases = []
        for car in cars:
            purchase = PlatePurchaseResponse(
                purchase_id=f"purchase_{car.id}",
                car_id=car.id,
                qr_code=car.qr_code,
                plate_number=car.plate_number,
                pricing=Pricing(
                    plate_price=2500,
                    smartstick_price=1000,
                    total_price=car.purchase_price
                ),
                purchase_date=car.purchase_date,
                status=car.status
            )
            purchases.append(purchase)
        
        return {
            "purchases": purchases,
            "total": total,
            "page": page,
            "size": size,
            "pages": (total + size - 1) // size
        }
    
    async def get_purchase_details(self, purchase_id: str, user_id: Optional[str] = None) -> PlatePurchaseResponse:
        """Get details of a specific purchase."""
        # Extract car_id from purchase_id (format: purchase_{car_id})
        if purchase_id.startswith("purchase_"):
            car_id = purchase_id.replace("purchase_", "")
        else:
            car_id = purchase_id
        
        car = await self.car_repo.get_by_id(car_id)
        if not car:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Purchase not found"
            )
        
        # Check user access if user_id is provided
        if user_id and car.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
        
        return PlatePurchaseResponse(
            purchase_id=f"purchase_{car.id}",
            car_id=car.id,
            qr_code=car.qr_code,
            plate_number=car.plate_number,
            pricing=Pricing(
                plate_price=2500,
                smartstick_price=1000,
                total_price=car.purchase_price
            ),
            purchase_date=car.purchase_date,
            status=car.status
        )
