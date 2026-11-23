import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database import Base

class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    target_url = Column(String(512), nullable=False)
    hostname = Column(String(255), nullable=False, index=True)
    ip_address = Column(String(128), default="")
    profile = Column(String(64), default="standard") # quick, standard, extended
    status = Column(String(64), default="queued") # queued, validating, running, analyzing, completed, completed_with_errors, failed, cancelled
    
    posture_score = Column(Integer, default=100) # 0 to 100
    score_rating = Column(String(64), default="Not Assessed")
    
    total_checks = Column(Integer, default=0)
    passed_checks = Column(Integer, default=0)
    warning_checks = Column(Integer, default=0)
    failed_checks = Column(Integer, default=0)
    
    critical_findings_count = Column(Integer, default=0)
    high_findings_count = Column(Integer, default=0)
    medium_findings_count = Column(Integer, default=0)
    low_findings_count = Column(Integer, default=0)
    info_findings_count = Column(Integer, default=0)
    
    start_time = Column(DateTime, default=datetime.utcnow)
    end_time = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, default=0.0)
    authorized = Column(Boolean, default=False)
    active_tests_approved = Column(Boolean, default=False)
    allow_local_scope = Column(Boolean, default=False)
    
    ai_summary = Column(Text, default="")
    business_impact = Column(Text, default="")
    remediation_summary = Column(Text, default="")
    executive_roadmap = Column(Text, default="")
    error_message = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    check_results = relationship("CheckResult", back_populates="assessment", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="assessment", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="assessment", cascade="all, delete-orphan")


class CheckResult(Base):
    __tablename__ = "check_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    assessment_id = Column(String(36), ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False)
    check_id = Column(String(64), nullable=False)
    check_name = Column(String(128), nullable=False)
    status = Column(String(32), nullable=False) # passed, warning, failed, skipped, error
    execution_time_ms = Column(Float, default=0.0)
    details = Column(Text, default="")
    evidence_json = Column(Text, default="{}")

    assessment = relationship("Assessment", back_populates="check_results")


class Finding(Base):
    __tablename__ = "findings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    assessment_id = Column(String(36), ForeignKey("assessments.id", ondelete="CASCADE"), nullable=False)
    check_id = Column(String(64), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(32), nullable=False) # critical, high, medium, low, informational
    confidence = Column(String(32), default="high") # high, medium, low
    impact = Column(Text, default="")
    likelihood = Column(Text, default="")
    affected_component = Column(String(128), default="")
    remediation = Column(Text, default="")
    verification_steps = Column(Text, default="")
    references_json = Column(Text, default="[]")
    raw_evidence = Column(Text, default="")
    first_detected = Column(DateTime, default=datetime.utcnow)

    assessment = relationship("Assessment", back_populates="findings")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    assessment_id = Column(String(36), ForeignKey("assessments.id", ondelete="CASCADE"), nullable=True)
    event_type = Column(String(64), nullable=False)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    assessment = relationship("Assessment", back_populates="audit_logs")
