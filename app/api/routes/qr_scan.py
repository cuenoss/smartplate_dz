
"""
API routes for QR Code scanning operations.
"""
from typing import Union

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_db, get_current_user
from app.models.user import User
from app.schemas.qr_scan import (
    QRScanRequest,
    QRScanResponse,
    QRScanErrorResponse,
    AdminQRScanResponse,
    UserQRScanResponse
)
from app.services.qr_scan_service import QRScanService

router = APIRouter(prefix="/qr-scan", tags=["QR Scan"])


@router.post(
    "/scan",
    response_model=Union[AdminQRScanResponse, UserQRScanResponse],
    summary="Scan QR code and get role-based vehicle information",
    responses={
        200: {"description": "QR code scanned successfully"},
        400: {"description": "Invalid QR code format"},
        404: {"description": "Vehicle not found"},
        401: {"description": "Authentication required"},
    },
    status_code=status.HTTP_200_OK
)
async def scan_qr_code(
    scan_request: QRScanRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> Union[AdminQRScanResponse, UserQRScanResponse]:
    """Scan a QR code and return information based on user role."""
    service = QRScanService(db)
    return await service.scan_qr_code(scan_request.qr_code, user)


@router.get(
    "/info/{qr_code}",
    response_model=dict,
    summary="Get basic QR code information",
    responses={
        200: {"description": "QR code information retrieved"},
        400: {"description": "Invalid QR code format"},
        404: {"description": "Vehicle not found"},
    },
    status_code=status.HTTP_200_OK
)
async def get_qr_info(
    qr_code: str,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Get basic QR code information without authentication."""
    service = QRScanService(db)
    return await service.get_qr_info(qr_code)


@router.post(
    "/validate",
    response_model=QRScanResponse,
    summary="Validate QR code format",
    responses={
        200: {"description": "QR code validation result"},
        400: {"description": "Invalid request"},
    },
    status_code=status.HTTP_200_OK
)
async def validate_qr_code(
    scan_request: QRScanRequest,
    db: AsyncSession = Depends(get_db)
) -> QRScanResponse:
    """Validate QR code format without full scan."""
    service = QRScanService(db)
    
    try:
        # Basic format validation
        if service._validate_qr_format(scan_request.qr_code):
            plate_number = service._extract_plate_from_qr(scan_request.qr_code)
            return QRScanResponse(
                success=True,
                data={
                    "qr_code": scan_request.qr_code,
                    "plate_number": plate_number,
                    "format_valid": True
                },
                message="QR code format is valid"
            )
        else:
            return QRScanResponse(
                success=False,
                data={
                    "qr_code": scan_request.qr_code,
                    "format_valid": False
                },
                message="Invalid QR code format"
            )
    except Exception as e:
        return QRScanResponse(
            success=False,
            data={"error": str(e)},
            message="QR code validation failed"
        )


@router.post(
    "/admin-scan",
    response_model=AdminQRScanResponse,
    summary="Admin QR code scan with full user information",
    responses={
        200: {"description": "Admin QR code scan successful"},
        400: {"description": "Invalid QR code format"},
        404: {"description": "Vehicle not found"},
        401: {"description": "Authentication required"},
        403: {"description": "Admin access required"},
    },
    status_code=status.HTTP_200_OK
)
async def admin_scan_qr_code(
    scan_request: QRScanRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> AdminQRScanResponse:
    """Admin QR code scan with full user and vehicle information."""
    user_role = user.role.value if hasattr(user.role, 'value') else str(user.role)
    if user_role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    service = QRScanService(db)
    return await service.scan_qr_code(scan_request.qr_code, user)


@router.post(
    "/user-scan",
    response_model=UserQRScanResponse,
    summary="User QR code scan with limited vehicle information",
    responses={
        200: {"description": "User QR code scan successful"},
        400: {"description": "Invalid QR code format"},
        404: {"description": "Vehicle not found"},
        401: {"description": "Authentication required"},
    },
    status_code=status.HTTP_200_OK
)
async def user_scan_qr_code(
    scan_request: QRScanRequest,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user)
) -> UserQRScanResponse:
    """User QR code scan with limited vehicle information."""
    service = QRScanService(db)
    return await service.scan_qr_code(scan_request.qr_code, user)
