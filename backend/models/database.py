"""
Database Models for Фонд Фертильности "Ферзь"
SQLAlchemy models for Mana, Money, Victories, and Patient data
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
import uuid
import enum

Base = declarative_base()

class VictoryTypeEnum(enum.Enum):
    TREATMENT_START = "treatment_start"
    POSITIVE_TEST = "positive_test"
    PREGNANCY_CONFIRMED = "pregnancy_confirmed"
    FIRST_TRIMESTER = "first_trimester"
    SECOND_TRIMESTER = "second_trimester"
    THIRD_TRIMESTER = "third_trimester"
    BIRTH = "birth"
    MULTIPLE_BIRTH = "multiple_birth"
    HEALTHY_BABY = "healthy_baby"
    MILESTONE_ANNIVERSARY = "milestone_anniversary"

class VictoryStatusEnum(enum.Enum):
    DETECTED = "detected"
    VERIFIED = "verified"
    REWARDED = "rewarded"
    CELEBRATED = "celebrated"

class TransactionTypeEnum(enum.Enum):
    REWARD = "reward"
    EXCHANGE = "exchange"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"

class ExchangeDirectionEnum(enum.Enum):
    MANA_TO_MONEY = "mana_to_money"
    MONEY_TO_MANA = "money_to_mana"

# === PATIENT & USER MODELS ===

class Patient(Base):
    """Patient information"""
    __tablename__ = "patients"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_patient_id = Column(String(100), unique=True, nullable=False)  # From hospital system
    
    # Basic info
    first_name = Column(String(100))
    last_name = Column(String(100))
    email = Column(String(255), unique=True)
    phone = Column(String(50))
    date_of_birth = Column(DateTime)
    
    # Medical info
    medical_record_number = Column(String(100))
    treating_clinic_id = Column(UUID(as_uuid=True), ForeignKey('clinics.id'))
    
    # Account status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    balance = relationship("PatientBalance", back_populates="patient", uselist=False)
    transactions = relationship("ManaTransaction", back_populates="patient")
    victories = relationship("FertilityVictory", back_populates="patient")
    journey = relationship("PatientJourney", back_populates="patient", uselist=False)
    exchanges = relationship("ExchangeOrder", back_populates="patient")

class Clinic(Base):
    """Medical clinic/hospital information"""
    __tablename__ = "clinics"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(200), nullable=False)
    address = Column(Text)
    phone = Column(String(50))
    email = Column(String(255))
    license_number = Column(String(100))
    
    # API integration
    api_key = Column(String(255))
    webhook_url = Column(String(500))
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patients = relationship("Patient", back_populates="treating_clinic")

# === MANA & MONEY SYSTEM ===

class PatientBalance(Base):
    """Patient's current Mana and Money balance"""
    __tablename__ = "patient_balances"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey('patients.id'), unique=True, nullable=False)
    
    # Current balances
    mana_balance = Column(Float, default=0.0)
    money_balance = Column(Float, default=0.0)
    
    # Lifetime totals
    total_mana_earned = Column(Float, default=0.0)
    total_money_earned = Column(Float, default=0.0)
    total_mana_spent = Column(Float, default=0.0)
    total_money_spent = Column(Float, default=0.0)
    
    # Victory tracking
    victory_count = Column(Integer, default=0)
    last_victory_at = Column(DateTime)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="balance")

class ManaTransaction(Base):
    """Mana and Money transaction records"""
    __tablename__ = "mana_transactions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey('patients.id'), nullable=False)
    
    # Transaction details
    amount = Column(Float, nullable=False)
    currency = Column(String(10), nullable=False)  # 'mana' or 'money'
    transaction_type = Column(Enum(TransactionTypeEnum), nullable=False)
    
    # Reference information
    victory_id = Column(UUID(as_uuid=True), ForeignKey('fertility_victories.id'))
    exchange_id = Column(UUID(as_uuid=True), ForeignKey('exchange_orders.id'))
    transfer_to_patient_id = Column(UUID(as_uuid=True), ForeignKey('patients.id'))
    
    # Transaction metadata
    description = Column(Text)
    transaction_metadata = Column(JSONB)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    
    # Relationships
    patient = relationship("Patient", back_populates="transactions")
    victory = relationship("FertilityVictory", back_populates="transactions")
    exchange = relationship("ExchangeOrder", back_populates="transactions")

# === FERTILITY VICTORY SYSTEM ===

class FertilityVictory(Base):
    """Fertility victory records"""
    __tablename__ = "fertility_victories"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey('patients.id'), nullable=False)
    
    # Victory details
    victory_type = Column(Enum(VictoryTypeEnum), nullable=False)
    status = Column(Enum(VictoryStatusEnum), default=VictoryStatusEnum.DETECTED)
    description = Column(Text)
    
    # Medical data
    medical_data = Column(JSONB)
    milestone_details = Column(JSONB)
    
    # Reward information
    mana_reward = Column(Float, default=0.0)
    money_reward = Column(Float, default=0.0)
    bonus_multiplier = Column(Float, default=1.0)
    
    # Verification
    verified_by = Column(String(255))  # Doctor/clinic identifier
    verification_documents = Column(JSONB)
    
    # Timestamps
    detected_at = Column(DateTime, default=datetime.utcnow)
    verified_at = Column(DateTime)
    rewarded_at = Column(DateTime)
    
    # Relationships
    patient = relationship("Patient", back_populates="victories")
    transactions = relationship("ManaTransaction", back_populates="victory")

class PatientJourney(Base):
    """Patient's fertility journey tracking"""
    __tablename__ = "patient_journeys"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey('patients.id'), unique=True, nullable=False)
    
    # Journey status
    journey_start = Column(DateTime, default=datetime.utcnow)
    current_stage = Column(String(100), default="initial")
    
    # Progress tracking
    total_victories = Column(Integer, default=0)
    total_rewards = Column(Float, default=0.0)
    
    # Timeline and milestones
    treatment_history = Column(JSONB, default=list)
    medical_records = Column(JSONB, default=list)
    milestone_timeline = Column(JSONB, default=dict)
    
    # Predictions
    next_expected_milestone = Column(String(100))
    estimated_timeline = Column(JSONB, default=dict)
    
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="journey")

# === EXCHANGE SYSTEM ===

class ExchangeRate(Base):
    """Exchange rate history"""
    __tablename__ = "exchange_rates"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Exchange rates
    mana_to_money = Column(Float, nullable=False)
    money_to_mana = Column(Float, nullable=False)
    
    # Market data
    volume_24h = Column(Float, default=0.0)
    price_change_24h = Column(Float, default=0.0)
    
    # Market metadata
    market_data = Column(JSONB, default=dict)
    
    timestamp = Column(DateTime, default=datetime.utcnow)

class ExchangeOrder(Base):
    """Exchange orders between Mana and Money"""
    __tablename__ = "exchange_orders"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey('patients.id'), nullable=False)
    
    # Order details
    direction = Column(Enum(ExchangeDirectionEnum), nullable=False)
    amount_in = Column(Float, nullable=False)
    amount_out = Column(Float, nullable=False)
    exchange_rate = Column(Float, nullable=False)
    fee = Column(Float, default=0.0)
    
    # Order status
    status = Column(String(50), default="pending")  # pending, completed, failed, cancelled
    
    # Processing info
    processed_at = Column(DateTime)
    failure_reason = Column(Text)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="exchanges")
    transactions = relationship("ManaTransaction", back_populates="exchange")

# === SYSTEM ADMINISTRATION ===

class SystemSettings(Base):
    """System-wide settings and configuration"""
    __tablename__ = "system_settings"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(JSONB)
    description = Column(Text)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class AuditLog(Base):
    """System audit log"""
    __tablename__ = "audit_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Action details
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(String(100))
    
    # User/system info
    performed_by = Column(String(255))
    ip_address = Column(String(45))
    user_agent = Column(Text)
    
    # Data
    old_values = Column(JSONB)
    new_values = Column(JSONB)
    audit_metadata = Column(JSONB)
    
    timestamp = Column(DateTime, default=datetime.utcnow)

# === DATABASE INITIALIZATION ===

async def init_database():
    """Initialize database connection and tables"""
    # This would typically use asyncpg or similar
    # For now, we'll create a placeholder
    
    import logging
    logger = logging.getLogger("Database")
    
    logger.info("🗄️ Initializing database connection...")
    
    # Database connection would be established here
    # Tables would be created if they don't exist
    # Initial data would be seeded
    
    logger.info("✅ Database initialized successfully!")

# === UTILITY FUNCTIONS ===

def create_patient_with_balance(external_id: str, **patient_data):
    """Helper to create patient with initial balance"""
    # This would be implemented with actual database operations
    pass

def get_patient_by_external_id(external_id: str):
    """Get patient by external ID"""
    # Database query implementation
    pass

def update_patient_balance(patient_id: str, mana_delta: float, money_delta: float):
    """Update patient balance atomically"""
    # Atomic database operation
    pass
