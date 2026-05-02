"""
API routes for Plate Purchase operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.db.session import get_db as get_db_session
from app.models.user import User, UserRole
from app.schemas.plate_purchase import (
    PlatePurchaseRequest,
    PlatePurchaseResponse,
    QRCodeGenerationResponse
)
from app.services.plate_purchase_service import PlatePurchaseService

router = APIRouter(prefix="/plate-purchase", tags=["Plate Purchase"])


@router.post(
    "/purchase",
    response_model=PlatePurchaseResponse,
    summary="Purchase a license plate",
    responses={
        201: {"description": "Plate purchased successfully"},
        400: {"description": "Invalid purchase data or duplicate registration"},
        401: {"description": "Authentication required"},
        403: {"description": "Access denied"},
    },
    status_code=status.HTTP_201_CREATED
)
async def purchase_plate(
    purchase_data: PlatePurchaseRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> PlatePurchaseResponse:
    """Purchase a new license plate with automatic QR code generation."""
    service = PlatePurchaseService(db)
    return await service.purchase_plate(purchase_data, user.id)


@router.post(
    "/purchase-with-documents",
    response_model=PlatePurchaseResponse,
    summary="Purchase a license plate with document upload",
    responses={
        201: {"description": "Plate purchased successfully with documents"},
        400: {"description": "Invalid purchase data or file upload error"},
        401: {"description": "Authentication required"},
        403: {"description": "Access denied"},
    },
    status_code=status.HTTP_201_CREATED
)
async def purchase_plate_with_documents(
    purchase_data: PlatePurchaseRequest,
    vehicle_registration: UploadFile = File(..., description="Vehicle registration document"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> PlatePurchaseResponse:
    """Purchase a new license plate with document upload."""
    # Validate file type
    if not vehicle_registration.content_type.startswith('image/') and not vehicle_registration.content_type == 'application/pdf':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vehicle registration must be an image or PDF file"
        )
    
    # Upload file (you'll need to implement file upload logic)
    # For now, we'll simulate file upload
    file_url = await _upload_file(vehicle_registration, user.id)
    
    # Update purchase data with file URL
    purchase_data.vehicle_info.vehicle_registration_url = file_url
    
    service = PlatePurchaseService(db)
    return await service.purchase_plate(purchase_data, user.id)


@router.get(
    "/my-purchases",
    summary="Get user's plate purchases",
    responses={
        200: {"description": "Purchases retrieved successfully"},
        401: {"description": "Authentication required"},
    },
)
async def get_my_purchases(
    page: int = 1,
    size: int = 50,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Get all plate purchases for the current user."""
    service = PlatePurchaseService(db)
    return await service.get_user_purchases(user.id, page, size)


@router.get(
    "/purchase/{purchase_id}",
    response_model=PlatePurchaseResponse,
    summary="Get purchase details",
    responses={
        200: {"description": "Purchase details retrieved successfully"},
        404: {"description": "Purchase not found"},
        401: {"description": "Authentication required"},
        403: {"description": "Access denied"},
    },
)
async def get_purchase_details(
    purchase_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> PlatePurchaseResponse:
    """Get details of a specific plate purchase."""
    service = PlatePurchaseService(db)
    return await service.get_purchase_details(purchase_id, user.id)


@router.get(
    "/{car_id}/qr-code",
    response_model=QRCodeGenerationResponse,
    summary="Generate QR code for purchased plate",
    responses={
        200: {"description": "QR code generated successfully"},
        404: {"description": "Car not found"},
        401: {"description": "Authentication required"},
        403: {"description": "Access denied"},
    },
)
async def generate_qr_code(
    car_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> QRCodeGenerationResponse:
    """Generate QR code image for a purchased plate."""
    service = PlatePurchaseService(db)
    return await service.generate_qr_code_image(car_id, user.id)


@router.get(
    "/pricing",
    summary="Get current pricing information",
    responses={
        200: {"description": "Pricing information retrieved successfully"},
    },
)
async def get_pricing():
    """Get current pricing for plates and smartsticks."""
    return {
        "standard_plate": {
            "name": "Plaque d'immatriculation Standard",
            "description": "Standard License Plates",
            "price": 2500,
            "currency": "DZD"
        },
        "smartstick": {
            "name": "Smartsticks",
            "description": "Smartstick accessory",
            "price": 1000,
            "currency": "DZD"
        },
        "total_with_smartstick": 3500,
        "total_without_smartstick": 2500,
        "currency": "DZD"
    }


# Admin endpoints
@router.get(
    "/admin/all-purchases",
    summary="Get all plate purchases (Admin only)",
    responses={
        200: {"description": "All purchases retrieved successfully"},
        401: {"description": "Authentication required"},
        403: {"description": "Admin access required"},
    },
)
async def get_all_purchases(
    page: int = 1,
    size: int = 50,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Get all plate purchases (Admin only)."""
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    service = PlatePurchaseService(db)
    return await service.get_user_purchases(None, page, size)  # None means all users


@router.get(
    "/admin/purchase/{purchase_id}",
    response_model=PlatePurchaseResponse,
    summary="Get any purchase details (Admin only)",
    responses={
        200: {"description": "Purchase details retrieved successfully"},
        404: {"description": "Purchase not found"},
        401: {"description": "Authentication required"},
        403: {"description": "Admin access required"},
    },
)
async def admin_get_purchase_details(
    purchase_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> PlatePurchaseResponse:
    """Get details of any purchase (Admin only)."""
    if user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    service = PlatePurchaseService(db)
    return await service.get_purchase_details(purchase_id, None)  # None means admin access


async def _upload_file(file: UploadFile, user_id: str) -> str:
    """Upload file and return URL (placeholder implementation)."""
    # This is a placeholder - you'll need to implement actual file upload logic
    # For now, return a mock URL
    import os
    from datetime import datetime
    
    # Create uploads directory if it doesn't exist
    upload_dir = "uploads/vehicle_registrations"
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"{user_id}_{timestamp}_{file.filename}"
    file_path = os.path.join(upload_dir, filename)
    
    # Save file
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Return URL (in production, this would be a proper URL)
        return f"/static/uploads/vehicle_registrations/{filename}"
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload file: {str(e)}"
        )
