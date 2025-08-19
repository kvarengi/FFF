#!/usr/bin/env python3
"""
Фонд Фертильности "Ферзь" - Demo Script
Demonstrate the 1:1 Mana/Money reward system and Exchange Bot

This script shows how the system works with example fertility victories
and Mana ↔ Money exchanges.
"""

import asyncio
import random
from datetime import datetime, timedelta
from backend.services.mana_service import ManaService, RewardType
from backend.services.exchange_bot import ExchangeBot, ExchangeDirection
from backend.services.fertility_tracker import FertilityTracker, VictoryType

async def demo_fertility_victory_rewards():
    """Demonstrate the 1:1 Mana/Money reward system"""
    print("🎯 === FERTILITY VICTORY REWARDS DEMO ===")
    print("За каждую победу фертильности Фонд выделяет 1:1 Маны и Денег\n")
    
    # Initialize services
    mana_service = ManaService()
    fertility_tracker = FertilityTracker()
    
    await mana_service.initialize()
    await fertility_tracker.initialize()
    
    # Demo patient
    patient_id = "demo_patient_001"
    
    print(f"👤 Patient: {patient_id}")
    
    # Show initial balance
    balance = await mana_service.get_patient_balance(patient_id)
    print(f"💰 Initial Balance: {balance.mana_balance} Mana + {balance.money_balance} Money")
    print()
    
    # Simulate fertility victories
    victories = [
        (VictoryType.TREATMENT_START, "Patient started fertility treatment"),
        (VictoryType.POSITIVE_TEST, "Positive pregnancy test! 🎉"),
        (VictoryType.PREGNANCY_CONFIRMED, "Pregnancy confirmed by doctor"),
        (VictoryType.FIRST_TRIMESTER, "Successfully completed first trimester"),
        (VictoryType.BIRTH, "Healthy baby born! 👶")
    ]
    
    for victory_type, description in victories:
        print(f"🌟 {victory_type.value.replace('_', ' ').title()}: {description}")
        
        # Detect victory
        victory = await fertility_tracker.detect_victory(
            patient_id=patient_id,
            victory_type=victory_type,
            medical_data={"demo": True},
            description=description,
            auto_verify=True
        )
        
        # Process reward
        mana_tx, money_tx = await mana_service.process_fertility_victory(
            patient_id=patient_id,
            victory_type=RewardType.FERTILITY_VICTORY
        )
        
        print(f"   💎 Reward: {victory.mana_reward} Mana + {victory.money_reward} Money")
        print(f"   🎁 Bonus Multiplier: {victory.bonus_multiplier}x")
        print()
        
        # Small delay for demo effect
        await asyncio.sleep(1)
    
    # Show final balance
    final_balance = await mana_service.get_patient_balance(patient_id)
    print(f"🏆 Final Balance: {final_balance.mana_balance} Mana + {final_balance.money_balance} Money")
    print(f"📊 Total Earned: {final_balance.total_mana_earned} Mana + {final_balance.total_money_earned} Money")
    print(f"🎯 Victory Count: {final_balance.victory_count}")
    print()

async def demo_exchange_bot():
    """Demonstrate the Mana ↔ Money Exchange Bot"""
    print("🤖 === EXCHANGE BOT DEMO ===")
    print("Бот для обмена Мана ↔ Деньги\n")
    
    # Initialize exchange bot
    exchange_bot = ExchangeBot()
    await exchange_bot.initialize()
    await exchange_bot.start()
    
    patient_id = "demo_patient_002"
    
    print(f"👤 Patient: {patient_id}")
    
    # Show current exchange rates
    rate = await exchange_bot.get_current_rate()
    print(f"📈 Current Exchange Rates:")
    print(f"   1 Mana = {rate.mana_to_money:.4f} Money")
    print(f"   1 Money = {rate.money_to_mana:.4f} Mana")
    print(f"   Last Updated: {rate.timestamp.strftime('%H:%M:%S')}")
    print()
    
    # Demo exchanges
    exchanges = [
        (1000, ExchangeDirection.MANA_TO_MONEY, "Converting Mana to Money for medical expenses"),
        (500, ExchangeDirection.MONEY_TO_MANA, "Converting Money to Mana for future rewards"),
        (2000, ExchangeDirection.MANA_TO_MONEY, "Large Mana conversion")
    ]
    
    for amount, direction, reason in exchanges:
        print(f"💱 Exchange: {amount} {direction.value.split('_')[0]} → {direction.value.split('_')[2]}")
        print(f"   Reason: {reason}")
        
        # Simulate exchange
        simulation = await exchange_bot.simulate_exchange(amount, direction)
        
        if simulation['success']:
            print(f"   📥 Input: {simulation['amount_in']}")
            print(f"   📤 Output: {simulation['amount_out']:.2f}")
            print(f"   💳 Fee: {simulation['fee']:.2f}")
            print(f"   📊 Rate: {simulation['exchange_rate']:.4f}")
        else:
            print(f"   ❌ Error: {simulation['error']}")
        
        print()
        await asyncio.sleep(1)
    
    # Show market stats
    market_stats = await exchange_bot.get_market_stats()
    print("📊 Market Statistics:")
    print(f"   24h Volume: {market_stats['volume_24h']:.2f}")
    print(f"   Price Change 24h: {market_stats['price_change_24h']:.2f}%")
    print(f"   Fee Rate: {market_stats['fee_rate']:.1f}%")
    print()
    
    await exchange_bot.stop()

async def demo_patient_journey():
    """Demonstrate patient journey tracking"""
    print("🗺️ === PATIENT JOURNEY DEMO ===")
    print("Отслеживание пути пациента к победе\n")
    
    fertility_tracker = FertilityTracker()
    await fertility_tracker.initialize()
    
    patient_id = "demo_patient_003"
    
    # Show journey creation
    print(f"👤 Patient: {patient_id}")
    print("🌱 Starting fertility journey...")
    
    # Simulate journey over time
    journey_events = [
        (VictoryType.TREATMENT_START, "Initial consultation and treatment plan", 0),
        (VictoryType.POSITIVE_TEST, "First positive pregnancy test", 30),
        (VictoryType.PREGNANCY_CONFIRMED, "Medical confirmation", 35),
        (VictoryType.FIRST_TRIMESTER, "12 weeks milestone", 90),
        (VictoryType.SECOND_TRIMESTER, "24 weeks milestone", 180),
        (VictoryType.THIRD_TRIMESTER, "32 weeks milestone", 240),
        (VictoryType.BIRTH, "Healthy delivery", 280)
    ]
    
    start_date = datetime.now() - timedelta(days=300)
    
    for i, (victory_type, description, days_offset) in enumerate(journey_events):
        event_date = start_date + timedelta(days=days_offset)
        
        print(f"📅 Day {days_offset}: {victory_type.value.replace('_', ' ').title()}")
        print(f"   {description}")
        
        victory = await fertility_tracker.detect_victory(
            patient_id=patient_id,
            victory_type=victory_type,
            medical_data={"journey_day": days_offset, "event_date": event_date.isoformat()},
            description=description,
            auto_verify=True
        )
        
        print(f"   🎁 Reward: {victory.mana_reward} Mana + {victory.money_reward} Money")
        print()
        
        await asyncio.sleep(0.5)
    
    # Show final journey status
    journey = await fertility_tracker.get_patient_journey(patient_id)
    if journey:
        print("🏆 Journey Complete!")
        print(f"   Current Stage: {journey.current_stage}")
        print(f"   Total Victories: {journey.total_victories}")
        print(f"   Journey Duration: {(datetime.now() - journey.journey_start).days} days")
        print()

async def demo_system_statistics():
    """Show system-wide statistics"""
    print("📊 === SYSTEM STATISTICS ===")
    print("Общая статистика системы ФФФ\n")
    
    # Initialize services
    mana_service = ManaService()
    exchange_bot = ExchangeBot()
    fertility_tracker = FertilityTracker()
    
    await mana_service.initialize()
    await exchange_bot.initialize()
    await fertility_tracker.initialize()
    
    # Get statistics
    mana_stats = await mana_service.get_system_stats()
    victory_stats = await fertility_tracker.get_system_statistics()
    exchange_stats = await exchange_bot.get_market_stats()
    
    print("💎 Mana System:")
    print(f"   Total Mana in Circulation: {mana_stats['total_mana_in_circulation']:.2f}")
    print(f"   Total Money in Circulation: {mana_stats['total_money_in_circulation']:.2f}")
    print(f"   Total Patients: {mana_stats['total_patients']}")
    print(f"   Average Balance per Patient: {mana_stats['average_balance_per_patient']:.2f}")
    print()
    
    print("🎯 Victory Tracking:")
    print(f"   Total Fertility Victories: {victory_stats['total_victories']}")
    print(f"   Verified Victories: {victory_stats['verified_victories']}")
    print(f"   Total Rewards Distributed: {victory_stats['total_mana_rewards_distributed']:.2f} Mana + {victory_stats['total_money_rewards_distributed']:.2f} Money")
    print(f"   Average Reward per Victory: {victory_stats['average_rewards_per_victory']:.2f}")
    print()
    
    print("💱 Exchange Market:")
    print(f"   Current Rate (Mana→Money): {exchange_stats['current_rate']['mana_to_money']:.4f}")
    print(f"   24h Volume: {exchange_stats['volume_24h']:.2f}")
    print(f"   Total Orders: {exchange_stats['total_orders']}")
    print(f"   Active Orders: {exchange_stats['active_orders']}")
    print()

async def main():
    """Run the complete ФФФ demo"""
    print("🌸 Фонд Фертильности 'Ферзь' (ФФФ) - DEMO")
    print("=" * 60)
    print("За каждую победу фертильности Фонд выделяет 1:1 Маны и Денег")
    print("For each fertility victory, the Fund allocates 1:1 Mana and Money")
    print("=" * 60)
    print()
    
    try:
        # Run all demos
        await demo_fertility_victory_rewards()
        await asyncio.sleep(2)
        
        await demo_exchange_bot()
        await asyncio.sleep(2)
        
        await demo_patient_journey()
        await asyncio.sleep(2)
        
        await demo_system_statistics()
        
        print("✨ Demo completed successfully!")
        print("🚀 Ready to launch Фонд Фертильности 'Ферзь'!")
        
    except Exception as e:
        print(f"❌ Demo error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
