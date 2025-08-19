#!/usr/bin/env python3
"""
Фонд Фертильности "Ферзь" (ФФФ) - Main Application
Fertility Fund "Queen" - Revolutionary Mana & Money System

За каждую победу фертильности Фонд выделяет 1:1 Маны и Денег
For each fertility victory, the Fund allocates 1:1 Mana and Money

Featuring:
- 1:1 Mana/Money reward system for fertility victories
- Exchange Bot for Mana ↔ Money conversion
- Automated victory tracking and reward distribution
"""

import asyncio
import logging
from datetime import datetime
from pathlib import Path

# Core modules
from backend.api.main import create_app
from backend.services.mana_service import ManaService
from backend.services.exchange_bot import ExchangeBot
from backend.services.fertility_tracker import FertilityTracker
from backend.models.database import init_database

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/fff_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("ФФФ-System")

class FertilityFundSystem:
    """Main Фонд Фертильности "Ферзь" System"""
    
    def __init__(self):
        self.mana_service = ManaService()
        self.exchange_bot = ExchangeBot()
        self.fertility_tracker = FertilityTracker()
        self.app = None
        
    async def initialize(self):
        """Initialize all system components"""
        logger.info("🌸 Initializing Фонд Фертильности 'Ферзь' System...")
        
        # Initialize database
        await init_database()
        
        # Initialize services
        await self.mana_service.initialize()
        await self.exchange_bot.initialize()
        await self.fertility_tracker.initialize()
        
        # Create FastAPI app
        self.app = create_app()
        
        logger.info("✨ ФФФ System initialized successfully!")
        
    async def start_victory_monitoring(self):
        """Start monitoring for fertility victories"""
        logger.info("🎯 Starting fertility victory monitoring...")
        
        async def victory_handler(victory_data):
            """Handle fertility victory with 1:1 Mana/Money reward"""
            patient_id = victory_data['patient_id']
            victory_type = victory_data['type']  # pregnancy, birth, etc.
            
            # Calculate reward amount
            base_reward = 1000  # Base reward amount
            if victory_type == 'pregnancy':
                reward_amount = base_reward
            elif victory_type == 'birth':
                reward_amount = base_reward * 2
            elif victory_type == 'multiple_birth':
                reward_amount = base_reward * 3
            
            # Distribute 1:1 Mana and Money
            await self.mana_service.award_mana(patient_id, reward_amount)
            await self.mana_service.award_money(patient_id, reward_amount)
            
            logger.info(f"🎉 Victory reward distributed: {reward_amount} Mana + {reward_amount} Money to patient {patient_id}")
            
        # Set up victory monitoring
        await self.fertility_tracker.start_monitoring(victory_handler)
        
    async def start_exchange_bot(self):
        """Start the Mana ↔ Money Exchange Bot"""
        logger.info("🤖 Starting Exchange Bot for Mana ↔ Money conversion...")
        await self.exchange_bot.start()
        
    async def run(self):
        """Run the complete ФФФ system"""
        await self.initialize()
        
        # Start background services
        await asyncio.gather(
            self.start_victory_monitoring(),
            self.start_exchange_bot(),
        )
        
        logger.info("🚀 Фонд Фертильности 'Ферзь' is now running!")
        
        # Keep the system running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("🛑 Shutting down ФФФ System...")
            await self.shutdown()
            
    async def shutdown(self):
        """Graceful shutdown"""
        await self.exchange_bot.stop()
        await self.fertility_tracker.stop()
        logger.info("👋 ФФФ System shutdown complete")

async def main():
    """Main entry point"""
    print("""
    🌸 Фонд Фертильности "Ферзь" (ФФФ) 🌸
    ═══════════════════════════════════════════
    
    За каждую победу фертильности:
    💎 1:1 Mana + Money rewards
    🤖 Exchange Bot: Mana ↔ Money
    🎯 Automatic victory tracking
    
    Starting system...
    """)
    
    system = FertilityFundSystem()
    await system.run()

if __name__ == "__main__":
    # Ensure logs directory exists
    Path("logs").mkdir(exist_ok=True)
    
    # Run the system
    asyncio.run(main())
