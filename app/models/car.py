"""
Car model for SmartPlate vehicle management system.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.ext.hybrid import hybrid_property

from app.db.session import Base


class Car(Base):
    """Car model for SmartPlate vehicle management."""
    __tablename__ = "cars"
    
    # Primary key
    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True)
    
    # Foreign key to user
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    
    # Plate information
    plate_number: Mapped[str] = mapped_column(String(20), nullable=False, unique=True, index=True)
    qr_code: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)  # QR code URL/data
    plate_photo_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # URL to plate photo
    
    # Vehicle details from purchase form
    chassis_number: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    vehicle_type: Mapped[str] = mapped_column(String(100), nullable=False)
    vehicle_brand: Mapped[str] = mapped_column(String(100), nullable=False)
    registration_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    fuel_type: Mapped[str] = mapped_column(String(20), nullable=False)  # petrol, diesel, lpg, hybrid
    vehicle_registration_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # URL to registration document
    
    # Purchase information
    purchase_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    include_smartstick: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    purchase_price: Mapped[int] = mapped_column(Integer, default=2500, nullable=False)  # Price in DZD
    
    # Document URLs
    assurance_paper_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # URL to assurance paper


    # Status and metadata
    status: Mapped[str] = mapped_column(
        String(20), 
        default="active", 
        nullable=False, 
        index=True
    )  # active, not_active
    
    # Metadata
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="cars")
    
    # Properties for status checking
    @hybrid_property
    def is_active_status(self) -> bool:
        """Check if car status is active."""
        return self.status == "active"
    
    @hybrid_property
    def is_not_active_status(self) -> bool:
        """Check if car status is not_active."""
        return self.status == "not_active"
    
        
    @property
    def ownership_duration_days(self) -> int:
        """Calculate ownership duration in days."""
        if self.created_at:
            return int((datetime.utcnow() - self.created_at).total_seconds() / (24 * 3600))
        return 0
    
        
    def __repr__(self) -> str:
        """String representation of Car model."""
        return f"<Car(plate_number='{self.plate_number}', status='{self.status}', user_id='{self.user_id}')>"
