"""
Fertility Victory Tracker - Système de suivi des victoires de fertilité
Отслеживание побед фертильности для ФФФ

Features:
- Real-time fertility milestone tracking
- Automated victory detection
- 1:1 Mana/Money reward triggers
- Medical milestone recognition
- Victory celebration system
"""

import asyncio
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from enum import Enum
import json

from .mana_service import ManaService, RewardType

logger = logging.getLogger("FertilityTracker")

class VictoryType(Enum):
    """Types of fertility victories"""
    TREATMENT_START = "treatment_start"          # Начало лечения
    POSITIVE_TEST = "positive_test"              # Положительный тест
    PREGNANCY_CONFIRMED = "pregnancy_confirmed"   # Подтверждение беременности
    FIRST_TRIMESTER = "first_trimester"          # Первый триместр
    SECOND_TRIMESTER = "second_trimester"        # Второй триместр
    THIRD_TRIMESTER = "third_trimester"          # Третий триместр
    BIRTH = "birth"                              # Рождение
    MULTIPLE_BIRTH = "multiple_birth"            # Многоплодные роды
    HEALTHY_BABY = "healthy_baby"                # Здоровый ребенок
    MILESTONE_ANNIVERSARY = "milestone_anniversary"  # Годовщина

class VictoryStatus(Enum):
    DETECTED = "detected"
    VERIFIED = "verified"
    REWARDED = "rewarded"
    CELEBRATED = "celebrated"

@dataclass
class FertilityVictory:
    """Fertility victory record"""
    id: str
    patient_id: str
    victory_type: VictoryType
    status: VictoryStatus
    detected_at: datetime
    verified_at: Optional[datetime]
    rewarded_at: Optional[datetime]
    
    # Victory details
    description: str
    medical_data: Dict
    milestone_details: Dict
    
    # Reward information
    mana_reward: float
    money_reward: float
    bonus_multiplier: float
    
    # Verification
    verified_by: Optional[str]  # Doctor/clinic ID
    verification_documents: List[str]

@dataclass
class PatientJourney:
    """Patient's fertility journey tracking"""
    patient_id: str
    journey_start: datetime
    current_stage: str
    total_victories: int
    total_rewards: float
    
    # Journey milestones
    milestones: List[FertilityVictory]
    treatment_history: List[Dict]
    medical_records: List[Dict]
    
    # Progress tracking
    next_expected_milestone: Optional[VictoryType]
    estimated_timeline: Optional[Dict]

class FertilityTracker:
    """Service for tracking fertility victories and triggering rewards"""
    
    def __init__(self):
        self.victories: List[FertilityVictory] = []
        self.patient_journeys: Dict[str, PatientJourney] = {}
        self.victory_handlers: List[Callable] = []
        self.is_monitoring = False
        
        # Victory reward mapping
        self.victory_rewards = {
            VictoryType.TREATMENT_START: 500,
            VictoryType.POSITIVE_TEST: 1000,
            VictoryType.PREGNANCY_CONFIRMED: 1500,
            VictoryType.FIRST_TRIMESTER: 1000,
            VictoryType.SECOND_TRIMESTER: 1000,
            VictoryType.THIRD_TRIMESTER: 1000,
            VictoryType.BIRTH: 3000,
            VictoryType.MULTIPLE_BIRTH: 5000,
            VictoryType.HEALTHY_BABY: 2000,
            VictoryType.MILESTONE_ANNIVERSARY: 500,
        }
        
        # Bonus multipliers for journey progress
        self.journey_bonuses = {
            "first_victory": 1.5,
            "completing_trimester": 1.2,
            "successful_birth": 2.0,
            "multiple_children": 1.3,
        }
        
    async def initialize(self):
        """Initialize the Fertility Tracker"""
        logger.info("🎯 Initializing Fertility Victory Tracker...")
        await self._load_existing_journeys()
        logger.info("✨ Fertility Tracker ready to detect victories!")
        
    async def _load_existing_journeys(self):
        """Load existing patient journeys from database"""
        # Simulate some existing patient journeys
        sample_patients = ["patient_001", "patient_002", "patient_003"]
        
        for patient_id in sample_patients:
            journey = PatientJourney(
                patient_id=patient_id,
                journey_start=datetime.now() - timedelta(days=random.randint(30, 365)),
                current_stage="treatment",
                total_victories=0,
                total_rewards=0.0,
                milestones=[],
                treatment_history=[],
                medical_records=[],
                next_expected_milestone=VictoryType.POSITIVE_TEST,
                estimated_timeline={}
            )
            
            self.patient_journeys[patient_id] = journey
            
    async def start_monitoring(self, victory_handler: Callable):
        """Start monitoring for fertility victories"""
        self.victory_handlers.append(victory_handler)
        self.is_monitoring = True
        
        logger.info("👀 Started monitoring for fertility victories")
        
        # Start background monitoring tasks
        asyncio.create_task(self._monitor_medical_updates())
        asyncio.create_task(self._check_milestone_anniversaries())
        
    async def stop(self):
        """Stop monitoring"""
        self.is_monitoring = False
        logger.info("🛑 Fertility monitoring stopped")
        
    async def _monitor_medical_updates(self):
        """Monitor for medical updates that indicate victories"""
        while self.is_monitoring:
            try:
                # This would integrate with medical systems/APIs
                # For demo, we'll simulate some victories
                await self._simulate_victory_detection()
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error monitoring medical updates: {e}")
                await asyncio.sleep(300)
                
    async def _simulate_victory_detection(self):
        """Simulate detection of fertility victories"""
        import random
        
        # Randomly trigger victories for demo
        if random.random() < 0.1:  # 10% chance per check
            patient_id = random.choice(list(self.patient_journeys.keys()))
            victory_types = list(VictoryType)
            victory_type = random.choice(victory_types)
            
            await self.detect_victory(
                patient_id=patient_id,
                victory_type=victory_type,
                medical_data={"simulated": True},
                description=f"Simulated {victory_type.value} for demo"
            )
            
    async def detect_victory(self, patient_id: str, victory_type: VictoryType,
                           medical_data: Dict, description: str = "",
                           auto_verify: bool = False) -> FertilityVictory:
        """Detect and record a fertility victory"""
        
        # Get or create patient journey
        if patient_id not in self.patient_journeys:
            await self._create_patient_journey(patient_id)
            
        journey = self.patient_journeys[patient_id]
        
        # Calculate rewards
        base_reward = self.victory_rewards.get(victory_type, 1000)
        bonus_multiplier = await self._calculate_bonus_multiplier(patient_id, victory_type)
        
        mana_reward = base_reward * bonus_multiplier
        money_reward = base_reward * bonus_multiplier  # 1:1 ratio
        
        # Create victory record
        victory = FertilityVictory(
            id=f"victory_{datetime.now().timestamp()}_{patient_id}",
            patient_id=patient_id,
            victory_type=victory_type,
            status=VictoryStatus.VERIFIED if auto_verify else VictoryStatus.DETECTED,
            detected_at=datetime.now(),
            verified_at=datetime.now() if auto_verify else None,
            rewarded_at=None,
            description=description,
            medical_data=medical_data,
            milestone_details={},
            mana_reward=mana_reward,
            money_reward=money_reward,
            bonus_multiplier=bonus_multiplier,
            verified_by=None,
            verification_documents=[]
        )
        
        # Add to records
        self.victories.append(victory)
        journey.milestones.append(victory)
        journey.total_victories += 1
        
        # Update journey status
        await self._update_journey_progress(journey, victory_type)
        
        logger.info(f"🎉 Fertility victory detected: {patient_id} - {victory_type.value}")
        
        # If auto-verified, process immediately
        if auto_verify:
            await self._process_verified_victory(victory)
            
        return victory
        
    async def _create_patient_journey(self, patient_id: str):
        """Create a new patient journey"""
        journey = PatientJourney(
            patient_id=patient_id,
            journey_start=datetime.now(),
            current_stage="initial",
            total_victories=0,
            total_rewards=0.0,
            milestones=[],
            treatment_history=[],
            medical_records=[],
            next_expected_milestone=VictoryType.TREATMENT_START,
            estimated_timeline={}
        )
        
        self.patient_journeys[patient_id] = journey
        logger.info(f"🌱 Created new fertility journey for {patient_id}")
        
    async def _calculate_bonus_multiplier(self, patient_id: str, victory_type: VictoryType) -> float:
        """Calculate bonus multiplier based on journey progress"""
        journey = self.patient_journeys[patient_id]
        multiplier = 1.0
        
        # First victory bonus
        if journey.total_victories == 0:
            multiplier *= self.journey_bonuses["first_victory"]
            
        # Milestone completion bonuses
        if victory_type in [VictoryType.FIRST_TRIMESTER, VictoryType.SECOND_TRIMESTER, VictoryType.THIRD_TRIMESTER]:
            multiplier *= self.journey_bonuses["completing_trimester"]
            
        # Birth bonus
        if victory_type in [VictoryType.BIRTH, VictoryType.MULTIPLE_BIRTH]:
            multiplier *= self.journey_bonuses["successful_birth"]
            
        # Multiple children bonus
        birth_victories = len([v for v in journey.milestones if v.victory_type == VictoryType.BIRTH])
        if birth_victories > 0:
            multiplier *= self.journey_bonuses["multiple_children"]
            
        return round(multiplier, 2)
        
    async def _update_journey_progress(self, journey: PatientJourney, victory_type: VictoryType):
        """Update patient journey progress"""
        
        # Update current stage based on victory type
        stage_mapping = {
            VictoryType.TREATMENT_START: "treatment",
            VictoryType.POSITIVE_TEST: "early_pregnancy",
            VictoryType.PREGNANCY_CONFIRMED: "confirmed_pregnancy",
            VictoryType.FIRST_TRIMESTER: "first_trimester",
            VictoryType.SECOND_TRIMESTER: "second_trimester",
            VictoryType.THIRD_TRIMESTER: "third_trimester",
            VictoryType.BIRTH: "postpartum",
            VictoryType.HEALTHY_BABY: "parenting"
        }
        
        if victory_type in stage_mapping:
            journey.current_stage = stage_mapping[victory_type]
            
        # Predict next milestone
        next_milestone_mapping = {
            VictoryType.TREATMENT_START: VictoryType.POSITIVE_TEST,
            VictoryType.POSITIVE_TEST: VictoryType.PREGNANCY_CONFIRMED,
            VictoryType.PREGNANCY_CONFIRMED: VictoryType.FIRST_TRIMESTER,
            VictoryType.FIRST_TRIMESTER: VictoryType.SECOND_TRIMESTER,
            VictoryType.SECOND_TRIMESTER: VictoryType.THIRD_TRIMESTER,
            VictoryType.THIRD_TRIMESTER: VictoryType.BIRTH,
            VictoryType.BIRTH: VictoryType.HEALTHY_BABY,
        }
        
        if victory_type in next_milestone_mapping:
            journey.next_expected_milestone = next_milestone_mapping[victory_type]
            
    async def verify_victory(self, victory_id: str, verified_by: str,
                           verification_documents: List[str] = None) -> bool:
        """Verify a detected victory"""
        
        victory = next((v for v in self.victories if v.id == victory_id), None)
        if not victory:
            logger.warning(f"Victory not found for verification: {victory_id}")
            return False
            
        if victory.status != VictoryStatus.DETECTED:
            logger.warning(f"Victory already processed: {victory_id}")
            return False
            
        # Update verification info
        victory.status = VictoryStatus.VERIFIED
        victory.verified_at = datetime.now()
        victory.verified_by = verified_by
        victory.verification_documents = verification_documents or []
        
        # Process the verified victory
        await self._process_verified_victory(victory)
        
        logger.info(f"✅ Victory verified: {victory_id}")
        return True
        
    async def _process_verified_victory(self, victory: FertilityVictory):
        """Process a verified victory and trigger rewards"""
        
        # Trigger reward distribution through handlers
        for handler in self.victory_handlers:
            try:
                victory_data = {
                    "patient_id": victory.patient_id,
                    "type": victory.victory_type.value,
                    "mana_reward": victory.mana_reward,
                    "money_reward": victory.money_reward,
                    "description": victory.description,
                    "victory_id": victory.id
                }
                
                await handler(victory_data)
                
            except Exception as e:
                logger.error(f"Error calling victory handler: {e}")
                
        # Update victory status
        victory.status = VictoryStatus.REWARDED
        victory.rewarded_at = datetime.now()
        
        # Update journey totals
        journey = self.patient_journeys[victory.patient_id]
        journey.total_rewards += victory.mana_reward + victory.money_reward
        
        logger.info(f"💎 Victory rewards processed: {victory.patient_id} - {victory.mana_reward} Mana + {victory.money_reward} Money")
        
    async def _check_milestone_anniversaries(self):
        """Check for milestone anniversaries"""
        while self.is_monitoring:
            try:
                current_date = datetime.now().date()
                
                for journey in self.patient_journeys.values():
                    # Check for anniversary milestones
                    for milestone in journey.milestones:
                        if milestone.victory_type == VictoryType.BIRTH:
                            # Check for birth anniversary
                            birth_date = milestone.detected_at.date()
                            
                            # Check if it's been exactly 1 year, 2 years, etc.
                            years_passed = (current_date - birth_date).days // 365
                            
                            if years_passed > 0:
                                anniversary_date = birth_date.replace(year=birth_date.year + years_passed)
                                
                                if current_date == anniversary_date:
                                    # Trigger anniversary victory
                                    await self.detect_victory(
                                        patient_id=journey.patient_id,
                                        victory_type=VictoryType.MILESTONE_ANNIVERSARY,
                                        medical_data={"anniversary_years": years_passed},
                                        description=f"{years_passed} year anniversary of birth",
                                        auto_verify=True
                                    )
                                    
                await asyncio.sleep(86400)  # Check once per day
                
            except Exception as e:
                logger.error(f"Error checking anniversaries: {e}")
                await asyncio.sleep(3600)  # Retry in 1 hour
                
    async def get_patient_journey(self, patient_id: str) -> Optional[PatientJourney]:
        """Get patient's fertility journey"""
        return self.patient_journeys.get(patient_id)
        
    async def get_victory_history(self, patient_id: str) -> List[FertilityVictory]:
        """Get patient's victory history"""
        return [v for v in self.victories if v.patient_id == patient_id]
        
    async def get_pending_verifications(self) -> List[FertilityVictory]:
        """Get victories pending verification"""
        return [v for v in self.victories if v.status == VictoryStatus.DETECTED]
        
    async def get_system_statistics(self) -> Dict:
        """Get system-wide victory statistics"""
        
        total_victories = len(self.victories)
        verified_victories = len([v for v in self.victories if v.status == VictoryStatus.VERIFIED])
        rewarded_victories = len([v for v in self.victories if v.status == VictoryStatus.REWARDED])
        
        # Calculate total rewards distributed
        total_mana_rewards = sum(v.mana_reward for v in self.victories if v.status == VictoryStatus.REWARDED)
        total_money_rewards = sum(v.money_reward for v in self.victories if v.status == VictoryStatus.REWARDED)
        
        # Victory type breakdown
        victory_types_count = {}
        for victory in self.victories:
            victory_type = victory.victory_type.value
            victory_types_count[victory_type] = victory_types_count.get(victory_type, 0) + 1
            
        return {
            "total_victories": total_victories,
            "verified_victories": verified_victories,
            "rewarded_victories": rewarded_victories,
            "pending_verification": total_victories - verified_victories,
            "total_patients_with_journeys": len(self.patient_journeys),
            "total_mana_rewards_distributed": total_mana_rewards,
            "total_money_rewards_distributed": total_money_rewards,
            "victory_types_breakdown": victory_types_count,
            "average_rewards_per_victory": (total_mana_rewards + total_money_rewards) / max(rewarded_victories, 1)
        }
