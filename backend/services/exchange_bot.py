"""
Exchange Bot - Mana ↔ Money Conversion System
Бот обмена Мана ↔ Деньги для ФФФ

Features:
- Real-time Mana ↔ Money exchange
- Dynamic exchange rates
- Automated market making
- Transaction limits and fees
- Telegram bot interface
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import random
import json

logger = logging.getLogger("ExchangeBot")

class ExchangeDirection(Enum):
    MANA_TO_MONEY = "mana_to_money"
    MONEY_TO_MANA = "money_to_mana"

@dataclass
class ExchangeRate:
    """Current exchange rate between Mana and Money"""
    mana_to_money: float
    money_to_mana: float
    timestamp: datetime
    volume_24h: float
    price_change_24h: float

@dataclass
class ExchangeOrder:
    """Exchange order record"""
    id: str
    patient_id: str
    direction: ExchangeDirection
    amount_in: float
    amount_out: float
    exchange_rate: float
    fee: float
    timestamp: datetime
    status: str  # 'pending', 'completed', 'failed'

class ExchangeBot:
    """Automated Mana ↔ Money Exchange Bot"""
    
    def __init__(self):
        self.current_rate = ExchangeRate(
            mana_to_money=1.0,  # Base rate 1:1
            money_to_mana=1.0,
            timestamp=datetime.now(),
            volume_24h=0.0,
            price_change_24h=0.0
        )
        
        self.orders: List[ExchangeOrder] = []
        self.rate_history: List[ExchangeRate] = []
        self.is_running = False
        
        # Exchange parameters
        self.base_fee_rate = 0.02  # 2% base fee
        self.min_exchange_amount = 10.0
        self.max_exchange_amount = 10000.0
        self.rate_volatility = 0.05  # 5% max rate change
        
    async def initialize(self):
        """Initialize the Exchange Bot"""
        logger.info("🤖 Initializing Exchange Bot...")
        await self._load_exchange_data()
        logger.info("💱 Exchange Bot ready for Mana ↔ Money conversion!")
        
    async def _load_exchange_data(self):
        """Load historical exchange data"""
        # Simulate some historical data
        base_time = datetime.now() - timedelta(days=7)
        
        for i in range(168):  # 7 days * 24 hours
            rate_time = base_time + timedelta(hours=i)
            
            # Simulate rate fluctuations
            rate_change = random.uniform(-0.02, 0.02)  # ±2% change
            mana_to_money = max(0.8, min(1.2, 1.0 + rate_change))
            money_to_mana = 1.0 / mana_to_money
            
            rate = ExchangeRate(
                mana_to_money=mana_to_money,
                money_to_mana=money_to_mana,
                timestamp=rate_time,
                volume_24h=random.uniform(1000, 10000),
                price_change_24h=rate_change * 100
            )
            
            self.rate_history.append(rate)
            
        # Set current rate to the latest
        if self.rate_history:
            self.current_rate = self.rate_history[-1]
            
    async def start(self):
        """Start the Exchange Bot"""
        self.is_running = True
        logger.info("🚀 Exchange Bot started!")
        
        # Start background tasks
        asyncio.create_task(self._update_rates_periodically())
        asyncio.create_task(self._process_pending_orders())
        
    async def stop(self):
        """Stop the Exchange Bot"""
        self.is_running = False
        logger.info("🛑 Exchange Bot stopped")
        
    async def _update_rates_periodically(self):
        """Update exchange rates periodically"""
        while self.is_running:
            try:
                await self._update_exchange_rates()
                await asyncio.sleep(300)  # Update every 5 minutes
            except Exception as e:
                logger.error(f"Error updating exchange rates: {e}")
                await asyncio.sleep(60)
                
    async def _update_exchange_rates(self):
        """Update current exchange rates with market simulation"""
        
        # Calculate volume-based rate adjustment
        recent_volume = sum(
            order.amount_in for order in self.orders
            if order.timestamp > datetime.now() - timedelta(hours=1)
        )
        
        # Simulate market dynamics
        volume_impact = min(0.01, recent_volume / 100000)  # Max 1% impact
        random_volatility = random.uniform(-self.rate_volatility, self.rate_volatility)
        
        # Apply rate changes
        rate_change = volume_impact + random_volatility
        new_mana_to_money = max(0.7, min(1.3, self.current_rate.mana_to_money * (1 + rate_change)))
        new_money_to_mana = 1.0 / new_mana_to_money
        
        # Calculate 24h change
        yesterday_rate = None
        for rate in reversed(self.rate_history):
            if rate.timestamp <= datetime.now() - timedelta(hours=24):
                yesterday_rate = rate
                break
                
        price_change_24h = 0.0
        if yesterday_rate:
            price_change_24h = ((new_mana_to_money - yesterday_rate.mana_to_money) / yesterday_rate.mana_to_money) * 100
            
        # Update current rate
        self.current_rate = ExchangeRate(
            mana_to_money=new_mana_to_money,
            money_to_mana=new_money_to_mana,
            timestamp=datetime.now(),
            volume_24h=recent_volume,
            price_change_24h=price_change_24h
        )
        
        # Add to history
        self.rate_history.append(self.current_rate)
        
        # Keep only last 30 days of history
        cutoff_time = datetime.now() - timedelta(days=30)
        self.rate_history = [r for r in self.rate_history if r.timestamp > cutoff_time]
        
        logger.debug(f"📈 Exchange rate updated: 1 Mana = {new_mana_to_money:.4f} Money")
        
    async def get_current_rate(self) -> ExchangeRate:
        """Get current exchange rate"""
        return self.current_rate
        
    async def calculate_exchange(self, amount: float, direction: ExchangeDirection) -> Tuple[float, float]:
        """Calculate exchange amount and fee"""
        
        if amount < self.min_exchange_amount:
            raise ValueError(f"Minimum exchange amount is {self.min_exchange_amount}")
            
        if amount > self.max_exchange_amount:
            raise ValueError(f"Maximum exchange amount is {self.max_exchange_amount}")
            
        # Calculate base fee
        fee = amount * self.base_fee_rate
        amount_after_fee = amount - fee
        
        # Apply exchange rate
        if direction == ExchangeDirection.MANA_TO_MONEY:
            amount_out = amount_after_fee * self.current_rate.mana_to_money
        else:  # MONEY_TO_MANA
            amount_out = amount_after_fee * self.current_rate.money_to_mana
            
        return amount_out, fee
        
    async def create_exchange_order(self, patient_id: str, amount: float, 
                                  direction: ExchangeDirection) -> ExchangeOrder:
        """Create a new exchange order"""
        
        # Calculate exchange
        amount_out, fee = await self.calculate_exchange(amount, direction)
        
        # Get current rate for the direction
        if direction == ExchangeDirection.MANA_TO_MONEY:
            exchange_rate = self.current_rate.mana_to_money
        else:
            exchange_rate = self.current_rate.money_to_mana
            
        # Create order
        order = ExchangeOrder(
            id=f"ex_{datetime.now().timestamp()}_{patient_id}",
            patient_id=patient_id,
            direction=direction,
            amount_in=amount,
            amount_out=amount_out,
            exchange_rate=exchange_rate,
            fee=fee,
            timestamp=datetime.now(),
            status="pending"
        )
        
        self.orders.append(order)
        
        logger.info(f"💱 Exchange order created: {patient_id} - {amount} → {amount_out} ({direction.value})")
        
        return order
        
    async def _process_pending_orders(self):
        """Process pending exchange orders"""
        while self.is_running:
            try:
                pending_orders = [o for o in self.orders if o.status == "pending"]
                
                for order in pending_orders:
                    await self._execute_exchange_order(order)
                    
                await asyncio.sleep(10)  # Process every 10 seconds
                
            except Exception as e:
                logger.error(f"Error processing exchange orders: {e}")
                await asyncio.sleep(30)
                
    async def _execute_exchange_order(self, order: ExchangeOrder):
        """Execute an exchange order"""
        try:
            # This would integrate with the ManaService to actually transfer funds
            # For now, we'll just mark as completed
            
            order.status = "completed"
            
            logger.info(f"✅ Exchange order executed: {order.id}")
            
        except Exception as e:
            order.status = "failed"
            logger.error(f"❌ Exchange order failed: {order.id} - {e}")
            
    async def get_exchange_history(self, patient_id: str, limit: int = 50) -> List[ExchangeOrder]:
        """Get patient's exchange history"""
        patient_orders = [
            o for o in self.orders
            if o.patient_id == patient_id
        ]
        
        # Sort by timestamp (newest first)
        patient_orders.sort(key=lambda x: x.timestamp, reverse=True)
        
        return patient_orders[:limit]
        
    async def get_market_stats(self) -> Dict:
        """Get market statistics"""
        
        # Calculate 24h volume
        volume_24h = sum(
            order.amount_in for order in self.orders
            if order.timestamp > datetime.now() - timedelta(hours=24)
            and order.status == "completed"
        )
        
        # Calculate total exchange volume
        total_volume = sum(
            order.amount_in for order in self.orders
            if order.status == "completed"
        )
        
        return {
            "current_rate": {
                "mana_to_money": self.current_rate.mana_to_money,
                "money_to_mana": self.current_rate.money_to_mana,
                "last_updated": self.current_rate.timestamp.isoformat()
            },
            "volume_24h": volume_24h,
            "total_volume": total_volume,
            "price_change_24h": self.current_rate.price_change_24h,
            "total_orders": len(self.orders),
            "active_orders": len([o for o in self.orders if o.status == "pending"]),
            "fee_rate": self.base_fee_rate * 100,  # Convert to percentage
            "exchange_limits": {
                "min_amount": self.min_exchange_amount,
                "max_amount": self.max_exchange_amount
            }
        }
        
    async def get_rate_history(self, hours: int = 24) -> List[Dict]:
        """Get exchange rate history"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        recent_rates = [
            {
                "timestamp": rate.timestamp.isoformat(),
                "mana_to_money": rate.mana_to_money,
                "money_to_mana": rate.money_to_mana,
                "volume_24h": rate.volume_24h,
                "price_change_24h": rate.price_change_24h
            }
            for rate in self.rate_history
            if rate.timestamp > cutoff_time
        ]
        
        return recent_rates

    async def simulate_exchange(self, amount: float, direction: ExchangeDirection) -> Dict:
        """Simulate an exchange without executing it"""
        try:
            amount_out, fee = await self.calculate_exchange(amount, direction)
            
            return {
                "success": True,
                "amount_in": amount,
                "amount_out": amount_out,
                "fee": fee,
                "exchange_rate": self.current_rate.mana_to_money if direction == ExchangeDirection.MANA_TO_MONEY else self.current_rate.money_to_mana,
                "direction": direction.value,
                "estimated_completion": "Immediate"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
