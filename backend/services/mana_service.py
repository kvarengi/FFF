"""
Mana Service - Core Mana & Money Management System
Система управления Маной и Деньгами для ФФФ

Features:
- 1:1 Mana/Money reward distribution
- Balance tracking and management
- Transaction history
- Victory reward calculations
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger("ManaService")

class RewardType(Enum):
    FERTILITY_VICTORY = "fertility_victory"
    PREGNANCY = "pregnancy"
    BIRTH = "birth"
    MULTIPLE_BIRTH = "multiple_birth"
    MILESTONE = "milestone"

@dataclass
class ManaTransaction:
    """Mana transaction record"""
    id: str
    patient_id: str
    amount: float
    transaction_type: str  # 'reward', 'exchange', 'transfer'
    reward_type: Optional[RewardType]
    timestamp: datetime
    description: str
    metadata: Dict

@dataclass
class PatientBalance:
    """Patient's Mana and Money balance"""
    patient_id: str
    mana_balance: float
    money_balance: float
    total_mana_earned: float
    total_money_earned: float
    last_victory: Optional[datetime]
    victory_count: int

class ManaService:
    """Service for managing Mana and Money rewards"""
    
    def __init__(self):
        self.patient_balances: Dict[str, PatientBalance] = {}
        self.transactions: List[ManaTransaction] = []
        self.reward_rates = {
            RewardType.PREGNANCY: 1000,
            RewardType.BIRTH: 2000,
            RewardType.MULTIPLE_BIRTH: 3000,
            RewardType.MILESTONE: 500,
        }
        
    async def initialize(self):
        """Initialize the Mana service"""
        logger.info("💎 Initializing Mana Service...")
        # Load existing balances from database
        await self._load_balances()
        logger.info("✨ Mana Service ready!")
        
    async def _load_balances(self):
        """Load patient balances from database"""
        # This would connect to actual database
        # For now, we'll simulate some initial data
        sample_patients = ["patient_001", "patient_002", "patient_003"]
        
        for patient_id in sample_patients:
            self.patient_balances[patient_id] = PatientBalance(
                patient_id=patient_id,
                mana_balance=0.0,
                money_balance=0.0,
                total_mana_earned=0.0,
                total_money_earned=0.0,
                last_victory=None,
                victory_count=0
            )
            
    async def get_patient_balance(self, patient_id: str) -> PatientBalance:
        """Get patient's current balance"""
        if patient_id not in self.patient_balances:
            self.patient_balances[patient_id] = PatientBalance(
                patient_id=patient_id,
                mana_balance=0.0,
                money_balance=0.0,
                total_mana_earned=0.0,
                total_money_earned=0.0,
                last_victory=None,
                victory_count=0
            )
        return self.patient_balances[patient_id]
        
    async def award_mana(self, patient_id: str, amount: float, 
                        reward_type: RewardType = RewardType.FERTILITY_VICTORY,
                        description: str = "Fertility victory reward") -> ManaTransaction:
        """Award Mana to patient"""
        balance = await self.get_patient_balance(patient_id)
        
        # Update balance
        balance.mana_balance += amount
        balance.total_mana_earned += amount
        
        # Create transaction record
        transaction = ManaTransaction(
            id=f"mana_{datetime.now().timestamp()}",
            patient_id=patient_id,
            amount=amount,
            transaction_type="reward",
            reward_type=reward_type,
            timestamp=datetime.now(),
            description=description,
            metadata={"currency": "mana"}
        )
        
        self.transactions.append(transaction)
        
        logger.info(f"💎 Awarded {amount} Mana to {patient_id}")
        return transaction
        
    async def award_money(self, patient_id: str, amount: float,
                         reward_type: RewardType = RewardType.FERTILITY_VICTORY,
                         description: str = "Fertility victory reward") -> ManaTransaction:
        """Award Money to patient (1:1 with Mana)"""
        balance = await self.get_patient_balance(patient_id)
        
        # Update balance
        balance.money_balance += amount
        balance.total_money_earned += amount
        
        # Create transaction record
        transaction = ManaTransaction(
            id=f"money_{datetime.now().timestamp()}",
            patient_id=patient_id,
            amount=amount,
            transaction_type="reward",
            reward_type=reward_type,
            timestamp=datetime.now(),
            description=description,
            metadata={"currency": "money"}
        )
        
        self.transactions.append(transaction)
        
        logger.info(f"💰 Awarded {amount} Money to {patient_id}")
        return transaction
        
    async def process_fertility_victory(self, patient_id: str, 
                                      victory_type: RewardType,
                                      details: Dict = None) -> tuple[ManaTransaction, ManaTransaction]:
        """Process fertility victory with 1:1 Mana/Money reward"""
        
        balance = await self.get_patient_balance(patient_id)
        
        # Update victory tracking
        balance.last_victory = datetime.now()
        balance.victory_count += 1
        
        # Calculate reward amount
        reward_amount = self.reward_rates.get(victory_type, 1000)
        
        # Bonus for multiple victories
        if balance.victory_count > 1:
            bonus_multiplier = 1 + (balance.victory_count - 1) * 0.1  # 10% bonus per previous victory
            reward_amount = int(reward_amount * bonus_multiplier)
        
        description = f"Fertility victory: {victory_type.value}"
        if details:
            description += f" - {details.get('description', '')}"
            
        # Award 1:1 Mana and Money
        mana_transaction = await self.award_mana(
            patient_id, reward_amount, victory_type, description
        )
        
        money_transaction = await self.award_money(
            patient_id, reward_amount, victory_type, description
        )
        
        logger.info(f"🎉 Fertility victory processed for {patient_id}: {reward_amount} Mana + {reward_amount} Money")
        
        return mana_transaction, money_transaction
        
    async def transfer_mana(self, from_patient: str, to_patient: str, amount: float) -> bool:
        """Transfer Mana between patients"""
        from_balance = await self.get_patient_balance(from_patient)
        to_balance = await self.get_patient_balance(to_patient)
        
        if from_balance.mana_balance < amount:
            logger.warning(f"❌ Insufficient Mana balance for transfer: {from_patient}")
            return False
            
        # Process transfer
        from_balance.mana_balance -= amount
        to_balance.mana_balance += amount
        
        # Record transactions
        await self._record_transfer(from_patient, to_patient, amount, "mana")
        
        logger.info(f"🔄 Transferred {amount} Mana: {from_patient} → {to_patient}")
        return True
        
    async def _record_transfer(self, from_patient: str, to_patient: str, 
                              amount: float, currency: str):
        """Record transfer transactions"""
        timestamp = datetime.now()
        
        # Outgoing transaction
        out_transaction = ManaTransaction(
            id=f"transfer_out_{timestamp.timestamp()}",
            patient_id=from_patient,
            amount=-amount,
            transaction_type="transfer_out",
            reward_type=None,
            timestamp=timestamp,
            description=f"Transfer to {to_patient}",
            metadata={"currency": currency, "recipient": to_patient}
        )
        
        # Incoming transaction
        in_transaction = ManaTransaction(
            id=f"transfer_in_{timestamp.timestamp()}",
            patient_id=to_patient,
            amount=amount,
            transaction_type="transfer_in",
            reward_type=None,
            timestamp=timestamp,
            description=f"Transfer from {from_patient}",
            metadata={"currency": currency, "sender": from_patient}
        )
        
        self.transactions.extend([out_transaction, in_transaction])
        
    async def get_transaction_history(self, patient_id: str, 
                                    limit: int = 50) -> List[ManaTransaction]:
        """Get patient's transaction history"""
        patient_transactions = [
            t for t in self.transactions 
            if t.patient_id == patient_id
        ]
        
        # Sort by timestamp (newest first)
        patient_transactions.sort(key=lambda x: x.timestamp, reverse=True)
        
        return patient_transactions[:limit]
        
    async def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get top patients by total earnings"""
        leaderboard = []
        
        for balance in self.patient_balances.values():
            total_earnings = balance.total_mana_earned + balance.total_money_earned
            leaderboard.append({
                "patient_id": balance.patient_id,
                "total_earnings": total_earnings,
                "mana_earned": balance.total_mana_earned,
                "money_earned": balance.total_money_earned,
                "victory_count": balance.victory_count,
                "last_victory": balance.last_victory
            })
            
        # Sort by total earnings
        leaderboard.sort(key=lambda x: x["total_earnings"], reverse=True)
        
        return leaderboard[:limit]
        
    async def get_system_stats(self) -> Dict:
        """Get system-wide statistics"""
        total_mana = sum(b.mana_balance for b in self.patient_balances.values())
        total_money = sum(b.money_balance for b in self.patient_balances.values())
        total_patients = len(self.patient_balances)
        total_victories = sum(b.victory_count for b in self.patient_balances.values())
        
        return {
            "total_mana_in_circulation": total_mana,
            "total_money_in_circulation": total_money,
            "total_patients": total_patients,
            "total_fertility_victories": total_victories,
            "total_transactions": len(self.transactions),
            "average_balance_per_patient": (total_mana + total_money) / max(total_patients, 1)
        }
