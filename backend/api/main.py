"""
FastAPI Main Application for Фонд Фертильности "Ферзь"
Main API endpoints and application setup
"""

from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from datetime import datetime
from typing import Dict, List, Optional

from ..services.mana_service import ManaService, RewardType
from ..services.exchange_bot import ExchangeBot, ExchangeDirection
from ..services.fertility_tracker import FertilityTracker, VictoryType

logger = logging.getLogger("ФФФ-API")

# Global service instances
mana_service = ManaService()
exchange_bot = ExchangeBot()
fertility_tracker = FertilityTracker()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    logger.info("🌸 Starting Фонд Фертильности 'Ферзь' API...")
    
    await mana_service.initialize()
    await exchange_bot.initialize()
    await fertility_tracker.initialize()
    
    # Start services
    await exchange_bot.start()
    
    async def victory_handler(victory_data):
        """Handle fertility victories"""
        await mana_service.process_fertility_victory(
            victory_data['patient_id'],
            RewardType(victory_data['type']) if victory_data['type'] in [r.value for r in RewardType] else RewardType.FERTILITY_VICTORY
        )
    
    await fertility_tracker.start_monitoring(victory_handler)
    
    logger.info("✨ ФФФ API ready!")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down ФФФ API...")
    await exchange_bot.stop()
    await fertility_tracker.stop()

def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Фонд Фертильности 'Ферзь' API",
        description="""
        # 🌸 Fertility Fund "Queen" API
        
        ## Features
        - **1:1 Mana/Money Rewards** for fertility victories
        - **Exchange Bot** for Mana ↔ Money conversion  
        - **Victory Tracking** with automated rewards
        - **Patient Journey** monitoring
        
        За каждую победу фертильности Фонд выделяет 1:1 Маны и Денег
        """,
        version="1.0.0",
        lifespan=lifespan
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # === MANA & MONEY ENDPOINTS ===
    
    @app.get("/api/v1/balance/{patient_id}")
    async def get_patient_balance(patient_id: str):
        """Get patient's Mana and Money balance"""
        try:
            balance = await mana_service.get_patient_balance(patient_id)
            return {
                "success": True,
                "patient_id": patient_id,
                "mana_balance": balance.mana_balance,
                "money_balance": balance.money_balance,
                "total_mana_earned": balance.total_mana_earned,
                "total_money_earned": balance.total_money_earned,
                "victory_count": balance.victory_count,
                "last_victory": balance.last_victory.isoformat() if balance.last_victory else None
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/api/v1/victory/{patient_id}")
    async def report_fertility_victory(
        patient_id: str,
        victory_type: str,
        description: str = "",
        auto_verify: bool = False
    ):
        """Report a fertility victory"""
        try:
            # Convert string to VictoryType
            victory_type_enum = VictoryType(victory_type)
            
            victory = await fertility_tracker.detect_victory(
                patient_id=patient_id,
                victory_type=victory_type_enum,
                medical_data={"reported_via_api": True},
                description=description,
                auto_verify=auto_verify
            )
            
            return {
                "success": True,
                "victory_id": victory.id,
                "patient_id": patient_id,
                "victory_type": victory_type,
                "mana_reward": victory.mana_reward,
                "money_reward": victory.money_reward,
                "status": victory.status.value,
                "message": f"Victory recorded! {victory.mana_reward} Mana + {victory.money_reward} Money {'awarded' if auto_verify else 'pending verification'}"
            }
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid victory type: {victory_type}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/v1/victories/{patient_id}")
    async def get_patient_victories(patient_id: str):
        """Get patient's fertility victory history"""
        try:
            victories = await fertility_tracker.get_victory_history(patient_id)
            
            return {
                "success": True,
                "patient_id": patient_id,
                "total_victories": len(victories),
                "victories": [
                    {
                        "id": v.id,
                        "victory_type": v.victory_type.value,
                        "status": v.status.value,
                        "detected_at": v.detected_at.isoformat(),
                        "verified_at": v.verified_at.isoformat() if v.verified_at else None,
                        "mana_reward": v.mana_reward,
                        "money_reward": v.money_reward,
                        "description": v.description
                    }
                    for v in victories
                ]
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # === EXCHANGE BOT ENDPOINTS ===
    
    @app.get("/api/v1/exchange/rates")
    async def get_exchange_rates():
        """Get current Mana ↔ Money exchange rates"""
        try:
            rate = await exchange_bot.get_current_rate()
            market_stats = await exchange_bot.get_market_stats()
            
            return {
                "success": True,
                "rates": {
                    "mana_to_money": rate.mana_to_money,
                    "money_to_mana": rate.money_to_mana,
                    "last_updated": rate.timestamp.isoformat()
                },
                "market_stats": market_stats
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/api/v1/exchange/simulate")
    async def simulate_exchange(
        amount: float,
        direction: str  # "mana_to_money" or "money_to_mana"
    ):
        """Simulate an exchange without executing it"""
        try:
            direction_enum = ExchangeDirection(direction)
            result = await exchange_bot.simulate_exchange(amount, direction_enum)
            
            return {
                "success": True,
                "simulation": result
            }
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"Invalid direction: {direction}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/api/v1/exchange/{patient_id}")
    async def create_exchange_order(
        patient_id: str,
        amount: float,
        direction: str,
        background_tasks: BackgroundTasks
    ):
        """Create an exchange order"""
        try:
            direction_enum = ExchangeDirection(direction)
            
            # Create the exchange order
            order = await exchange_bot.create_exchange_order(
                patient_id=patient_id,
                amount=amount,
                direction=direction_enum
            )
            
            return {
                "success": True,
                "order_id": order.id,
                "patient_id": patient_id,
                "amount_in": order.amount_in,
                "amount_out": order.amount_out,
                "exchange_rate": order.exchange_rate,
                "fee": order.fee,
                "direction": order.direction.value,
                "status": order.status,
                "estimated_completion": "Processing..."
            }
            
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/v1/exchange/{patient_id}/history")
    async def get_exchange_history(patient_id: str, limit: int = 50):
        """Get patient's exchange history"""
        try:
            orders = await exchange_bot.get_exchange_history(patient_id, limit)
            
            return {
                "success": True,
                "patient_id": patient_id,
                "total_orders": len(orders),
                "orders": [
                    {
                        "id": o.id,
                        "direction": o.direction.value,
                        "amount_in": o.amount_in,
                        "amount_out": o.amount_out,
                        "exchange_rate": o.exchange_rate,
                        "fee": o.fee,
                        "status": o.status,
                        "timestamp": o.timestamp.isoformat()
                    }
                    for o in orders
                ]
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # === DASHBOARD & ANALYTICS ===
    
    @app.get("/api/v1/dashboard/{patient_id}")
    async def get_patient_dashboard(patient_id: str):
        """Get comprehensive patient dashboard"""
        try:
            # Get balance
            balance = await mana_service.get_patient_balance(patient_id)
            
            # Get journey
            journey = await fertility_tracker.get_patient_journey(patient_id)
            
            # Get recent transactions
            transactions = await mana_service.get_transaction_history(patient_id, 10)
            
            # Get recent exchanges
            exchanges = await exchange_bot.get_exchange_history(patient_id, 10)
            
            return {
                "success": True,
                "patient_id": patient_id,
                "balance": {
                    "mana": balance.mana_balance,
                    "money": balance.money_balance,
                    "total_earned": balance.total_mana_earned + balance.total_money_earned
                },
                "journey": {
                    "current_stage": journey.current_stage if journey else "Not started",
                    "total_victories": journey.total_victories if journey else 0,
                    "journey_start": journey.journey_start.isoformat() if journey else None,
                    "next_milestone": journey.next_expected_milestone.value if journey and journey.next_expected_milestone else None
                },
                "recent_activity": {
                    "transactions": len(transactions),
                    "exchanges": len(exchanges),
                    "last_victory": balance.last_victory.isoformat() if balance.last_victory else None
                }
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/v1/leaderboard")
    async def get_leaderboard(limit: int = 10):
        """Get top patients leaderboard"""
        try:
            leaderboard = await mana_service.get_leaderboard(limit)
            
            return {
                "success": True,
                "leaderboard": leaderboard
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/v1/stats/system")
    async def get_system_statistics():
        """Get system-wide statistics"""
        try:
            mana_stats = await mana_service.get_system_stats()
            victory_stats = await fertility_tracker.get_system_statistics()
            exchange_stats = await exchange_bot.get_market_stats()
            
            return {
                "success": True,
                "timestamp": datetime.now().isoformat(),
                "mana_system": mana_stats,
                "victory_tracking": victory_stats,
                "exchange_market": exchange_stats
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # === ADMIN ENDPOINTS ===
    
    @app.post("/api/v1/admin/verify-victory/{victory_id}")
    async def verify_victory(victory_id: str, verified_by: str):
        """Admin endpoint to verify a fertility victory"""
        try:
            success = await fertility_tracker.verify_victory(victory_id, verified_by)
            
            if success:
                return {
                    "success": True,
                    "message": f"Victory {victory_id} verified successfully",
                    "verified_by": verified_by
                }
            else:
                raise HTTPException(status_code=404, detail="Victory not found or already processed")
                
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/v1/admin/pending-verifications")
    async def get_pending_verifications():
        """Get all victories pending verification"""
        try:
            pending = await fertility_tracker.get_pending_verifications()
            
            return {
                "success": True,
                "total_pending": len(pending),
                "pending_victories": [
                    {
                        "id": v.id,
                        "patient_id": v.patient_id,
                        "victory_type": v.victory_type.value,
                        "detected_at": v.detected_at.isoformat(),
                        "description": v.description,
                        "potential_reward": v.mana_reward + v.money_reward
                    }
                    for v in pending
                ]
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint with system info"""
        return {
            "message": "🌸 Фонд Фертильности 'Ферзь' API",
            "description": "За каждую победу фертильности Фонд выделяет 1:1 Маны и Денег",
            "features": [
                "1:1 Mana/Money rewards",
                "Exchange Bot (Mana ↔ Money)",
                "Fertility victory tracking",
                "Patient journey monitoring"
            ],
            "version": "1.0.0",
            "docs": "/docs",
            "redoc": "/redoc"
        }
    
    return app
