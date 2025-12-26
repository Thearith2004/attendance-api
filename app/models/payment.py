import uuid
from datetime import datetime, date
from sqlalchemy import Column, String, DateTime, ForeignKey, Numeric, Date
from sqlalchemy.orm import relationship
from app.db.base import Base

class Payment(Base):
    __tablename__ = "payments"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    enrollment_id = Column(String, ForeignKey("enrollments.id"), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String, default="pending", nullable=False)  # pending | paid | overdue
    due_date = Column(Date, nullable=False)
    payment_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    enrollment = relationship("Enrollment", back_populates="payments")

