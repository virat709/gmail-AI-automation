from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    source_type = Column(String, index=True)  # e.g., "email", "form"
    source_identifier = Column(String)  # e.g., email address or form ID
    received_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String, default="pending")  # pending, processed, failed
    raw_content = Column(Text)  # The body of the email or form JSON

class ProcessedData(Base):
    __tablename__ = "processed_data"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"))
    ai_summary = Column(Text)
    extracted_json = Column(Text)  # JSON string of extracted fields
    action_taken = Column(String)  # e.g., "replied", "saved_to_sheets"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
