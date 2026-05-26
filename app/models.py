from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, DateTime, Boolean, Float, ForeignKey, Text
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    email = Column(String(100), unique=True, index=True)
    full_name = Column(String(100))
    is_admin = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ExpenseRule(Base):
    __tablename__ = "expense_rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    expense_type = Column(String(50), nullable=False)
    conditions = Column(JSONB, nullable=False)
    is_draft = Column(Boolean, default=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    versions = relationship("RuleVersion", back_populates="expense_rule")
    creator = relationship("User")


class RuleVersion(Base):
    __tablename__ = "rule_versions"

    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(Integer, ForeignKey("expense_rules.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    expense_type = Column(String(50), nullable=False)
    conditions = Column(JSONB, nullable=False)
    limit_amount = Column(Float, nullable=False)
    is_active = Column(Boolean, default=False)
    published_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    published_at = Column(DateTime, default=datetime.utcnow)

    expense_rule = relationship("ExpenseRule", back_populates="versions")
    publisher = relationship("User")
    validation_results = relationship("ValidationResult", back_populates="rule_version")


class ValidationRequest(Base):
    __tablename__ = "validation_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String(64), unique=True, index=True, nullable=False)
    call_api_key = Column(String(100), nullable=True)
    expense_type = Column(String(50), nullable=False)
    city = Column(String(100), nullable=True)
    employee_level = Column(String(50), nullable=True)
    amount = Column(Float, nullable=False)
    requested_at = Column(DateTime, default=datetime.utcnow)

    validation_results = relationship("ValidationResult", back_populates="validation_request")


class ValidationResult(Base):
    __tablename__ = "validation_results"

    id = Column(Integer, primary_key=True, index=True)
    validation_request_id = Column(Integer, ForeignKey("validation_requests.id"), nullable=False)
    rule_version_id = Column(Integer, ForeignKey("rule_versions.id"), nullable=True)
    input_amount = Column(Float, nullable=False)
    threshold = Column(Float, nullable=True)
    result = Column(String(50), nullable=False)
    explanation = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    validation_request = relationship("ValidationRequest", back_populates="validation_results")
    rule_version = relationship("RuleVersion", back_populates="validation_results")
