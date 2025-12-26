import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from app.db.base import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    action_type = Column(String, nullable=False)  # create | update | delete | activate | deactivate | etc.
    resource_type = Column(String, nullable=False)  # user | course | attendance | payment | etc.
    resource_id = Column(String, nullable=False)
    old_value = Column(JSON, nullable=True)  # Store old state as JSON
    new_value = Column(JSON, nullable=True)  # Store new state as JSON
    reason = Column(Text, nullable=True)  # Optional reason for the action
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="audit_logs")

