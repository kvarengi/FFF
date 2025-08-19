#!/usr/bin/env python3
"""
Quick System Test for Фонд Фертильности "Ферзь"
Test the core functionality without full startup
"""

import asyncio
import sys
from pathlib import Path

async def test_imports():
    """Test that all modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        from backend.services.mana_service import ManaService
        print("  ✅ ManaService")
        
        from backend.services.exchange_bot import ExchangeBot
        print("  ✅ ExchangeBot")
        
        from backend.services.fertility_tracker import FertilityTracker
        print("  ✅ FertilityTracker")
        
        from backend.api.main import create_app
        print("  ✅ FastAPI App")
        
        from backend.models.database import init_database
        print("  ✅ Database Models")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Import error: {e}")
        return False

async def test_core_functionality():
    """Test core system functionality"""
    print("\n⚡ Testing core functionality...")
    
    try:
        # Test ManaService
        from backend.services.mana_service import ManaService, RewardType
        mana_service = ManaService()
        await mana_service.initialize()
        
        # Test balance creation
        balance = await mana_service.get_patient_balance("test_patient")
        print(f"  ✅ Patient balance created: {balance.patient_id}")
        
        # Test reward processing
        mana_tx, money_tx = await mana_service.process_fertility_victory(
            "test_patient", RewardType.PREGNANCY
        )
        print(f"  ✅ Victory reward: {mana_tx.amount} Mana + {money_tx.amount} Money")
        
        # Test ExchangeBot
        from backend.services.exchange_bot import ExchangeBot, ExchangeDirection
        exchange_bot = ExchangeBot()
        await exchange_bot.initialize()
        
        # Test exchange simulation
        simulation = await exchange_bot.simulate_exchange(100, ExchangeDirection.MANA_TO_MONEY)
        print(f"  ✅ Exchange simulation: {simulation['success']}")
        
        # Test FertilityTracker
        from backend.services.fertility_tracker import FertilityTracker, VictoryType
        fertility_tracker = FertilityTracker()
        await fertility_tracker.initialize()
        
        # Test victory detection
        victory = await fertility_tracker.detect_victory(
            "test_patient", VictoryType.POSITIVE_TEST, {}, "Test victory"
        )
        print(f"  ✅ Victory detected: {victory.victory_type.value}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Functionality error: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_api_creation():
    """Test API app creation"""
    print("\n🌐 Testing API creation...")
    
    try:
        from backend.api.main import create_app
        app = create_app()
        
        print(f"  ✅ FastAPI app created: {app.title}")
        print(f"  ✅ Version: {app.version}")
        
        # Test that routes are registered
        routes = [route.path for route in app.routes if hasattr(route, 'path')]
        print(f"  ✅ Routes registered: {len(routes)} endpoints")
        
        # Key endpoints check
        key_endpoints = ['/api/v1/balance/{patient_id}', '/api/v1/exchange/rates', '/']
        for endpoint in key_endpoints:
            if any(endpoint.replace('{patient_id}', 'test') in route for route in routes):
                print(f"    ✅ {endpoint}")
            else:
                print(f"    ❌ {endpoint} missing")
        
        return True
        
    except Exception as e:
        print(f"  ❌ API creation error: {e}")
        return False

def test_file_structure():
    """Test that all required files exist"""
    print("\n📁 Testing file structure...")
    
    required_files = [
        "main.py",
        "requirements.txt",
        "start_fff.py", 
        "demo_fff.py",
        "backend/services/mana_service.py",
        "backend/services/exchange_bot.py",
        "backend/services/fertility_tracker.py",
        "backend/api/main.py",
        "backend/models/database.py",
        "README.md",
        "USAGE.md"
    ]
    
    all_exist = True
    
    for file_path in required_files:
        full_path = Path(file_path)
        if full_path.exists():
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} missing")
            all_exist = False
    
    return all_exist

async def run_system_test():
    """Run complete system test"""
    print("🌸 Фонд Фертильности 'Ферзь' - System Test")
    print("=" * 50)
    
    # Test file structure
    files_ok = test_file_structure()
    
    # Test imports
    imports_ok = await test_imports()
    
    # Test core functionality
    if imports_ok:
        functionality_ok = await test_core_functionality()
        api_ok = await test_api_creation()
    else:
        functionality_ok = False
        api_ok = False
    
    # Results
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    print(f"  📁 File Structure: {'✅ PASS' if files_ok else '❌ FAIL'}")
    print(f"  📦 Imports: {'✅ PASS' if imports_ok else '❌ FAIL'}")
    print(f"  ⚡ Core Functions: {'✅ PASS' if functionality_ok else '❌ FAIL'}")
    print(f"  🌐 API Creation: {'✅ PASS' if api_ok else '❌ FAIL'}")
    
    overall_success = all([files_ok, imports_ok, functionality_ok, api_ok])
    
    print(f"\n🎯 Overall: {'✅ SYSTEM READY' if overall_success else '❌ ISSUES FOUND'}")
    
    if overall_success:
        print("\n🚀 Next steps:")
        print("  1. Run demo: python demo_fff.py")
        print("  2. Start system: python start_fff.py")
        print("  3. API docs: http://localhost:8000/docs")
    
    return overall_success

if __name__ == "__main__":
    try:
        success = asyncio.run(run_system_test())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
