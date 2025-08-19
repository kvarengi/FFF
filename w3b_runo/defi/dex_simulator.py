"""
DEX Trading Simulator for w3b_руно ФФФ
Симулятор торгов на децентрализованной бирже для токенов ФФФ

Features:
- Realistic AMM trading simulation
- Dynamic pricing based on user growth
- Multiple revenue streams modeling
- Prediction markets integration
- Tokenized education & parenting
"""

import asyncio
import logging
import math
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json

logger = logging.getLogger("w3b_руно.DEXSimulator")

class TokenType(Enum):
    """Types of tokens in the ecosystem"""
    FMT = "fmt"                    # ФФФ Marketing Token
    MANA = "mana"                  # Mana rewards token
    PREDICTION = "prediction"       # Prediction market tokens
    EDUCATION = "education"         # Education/parenting tokens
    MORTGAGE = "mortgage"          # Mortgage/insurance tokens

class MarketPhase(Enum):
    """Market development phases"""
    BOOTSTRAP = "bootstrap"         # 1-100 users
    GROWTH = "growth"              # 100-1000 users
    EXPANSION = "expansion"         # 1000-5000 users
    MATURITY = "maturity"          # 5000-10000 users

@dataclass
class TokenMetrics:
    """Token metrics and pricing data"""
    symbol: str
    price_usd: float
    price_rub: float
    market_cap_usd: float
    market_cap_rub: float
    volume_24h_usd: float
    total_supply: int
    circulating_supply: int
    price_change_24h: float
    liquidity_usd: float

@dataclass
class LiquidityPool:
    """AMM Liquidity Pool"""
    token_a: str
    token_b: str
    reserve_a: float
    reserve_b: float
    lp_token_supply: float
    fee_percentage: float
    volume_24h: float
    apy: float

@dataclass
class PredictionMarket:
    """Prediction market for Mana to Bitcoin price"""
    market_id: str
    question: str
    end_date: datetime
    total_volume: float
    yes_shares: float
    no_shares: float
    current_price: float
    max_payout: float
    participants: int

@dataclass
class UserGrowthMetrics:
    """User growth and economic impact"""
    total_users: int
    active_users: int
    phase: MarketPhase
    daily_new_users: int
    retention_rate: float
    avg_transaction_value: float
    total_tvl: float  # Total Value Locked

class DEXSimulator:
    """Advanced DEX trading simulator for ФФФ ecosystem"""
    
    def __init__(self):
        # Exchange rates
        self.usd_to_rub = 92.0  # Current USD/RUB rate
        self.btc_to_usd = 67000.0  # Current BTC price
        
        # Token supplies
        self.token_supplies = {
            TokenType.FMT: 1_000_000_000,      # 1B FMT
            TokenType.MANA: 10_000_000_000,    # 10B MANA
            TokenType.PREDICTION: 100_000_000,  # 100M PREDICT
            TokenType.EDUCATION: 500_000_000,   # 500M EDU
            TokenType.MORTGAGE: 200_000_000     # 200M MORT
        }
        
        # Initial prices (USD)
        self.initial_prices = {
            TokenType.FMT: 0.01,       # $0.01
            TokenType.MANA: 0.001,     # $0.001
            TokenType.PREDICTION: 0.05, # $0.05
            TokenType.EDUCATION: 0.02,  # $0.02
            TokenType.MORTGAGE: 0.10    # $0.10
        }
        
        # Current token metrics
        self.token_metrics: Dict[TokenType, TokenMetrics] = {}
        
        # Liquidity pools
        self.liquidity_pools: List[LiquidityPool] = []
        
        # Prediction markets
        self.prediction_markets: List[PredictionMarket] = []
        
        # User growth simulation
        self.user_metrics = UserGrowthMetrics(
            total_users=1,
            active_users=1,
            phase=MarketPhase.BOOTSTRAP,
            daily_new_users=0,
            retention_rate=0.8,
            avg_transaction_value=100.0,
            total_tvl=1000.0
        )
        
        # Revenue streams
        self.revenue_streams = {}
        
    async def initialize(self):
        """Initialize DEX simulator"""
        logger.info("🏦 Initializing DEX Simulator...")
        
        # Initialize token metrics
        await self._initialize_token_metrics()
        
        # Create liquidity pools
        await self._create_liquidity_pools()
        
        # Setup prediction markets
        await self._setup_prediction_markets()
        
        # Initialize revenue streams
        await self._setup_revenue_streams()
        
        logger.info("✨ DEX Simulator ready for trading!")
        
    async def _initialize_token_metrics(self):
        """Initialize all token metrics"""
        
        for token_type, initial_price in self.initial_prices.items():
            supply = self.token_supplies[token_type]
            circulating = int(supply * 0.4)  # 40% circulating initially
            
            metrics = TokenMetrics(
                symbol=token_type.value.upper(),
                price_usd=initial_price,
                price_rub=initial_price * self.usd_to_rub,
                market_cap_usd=initial_price * circulating,
                market_cap_rub=initial_price * circulating * self.usd_to_rub,
                volume_24h_usd=1000.0,
                total_supply=supply,
                circulating_supply=circulating,
                price_change_24h=0.0,
                liquidity_usd=10000.0
            )
            
            self.token_metrics[token_type] = metrics
            
        logger.info(f"💎 Initialized {len(self.token_metrics)} token metrics")
        
    async def _create_liquidity_pools(self):
        """Create AMM liquidity pools"""
        
        # Major trading pairs
        pairs = [
            ("FMT", "USDT", 100000, 1000000, 0.003),  # FMT/USDT
            ("MANA", "FMT", 1000000, 10000, 0.003),   # MANA/FMT
            ("PREDICT", "USDT", 50000, 2500000, 0.005), # PREDICT/USDT
            ("EDU", "FMT", 200000, 4000, 0.003),      # EDU/FMT
            ("MORT", "USDT", 10000, 1000000, 0.005),  # MORT/USDT
        ]
        
        for token_a, token_b, reserve_a, reserve_b, fee in pairs:
            # Calculate LP token supply using geometric mean
            lp_supply = math.sqrt(reserve_a * reserve_b)
            
            # Calculate 24h volume (simulate)
            volume_24h = random.uniform(50000, 500000)
            
            # Calculate APY based on fees and volume
            pool_tvl = reserve_a * self._get_token_price_usd(token_a) + reserve_b * self._get_token_price_usd(token_b)
            daily_fees = volume_24h * fee
            apy = (daily_fees * 365 / pool_tvl) * 100 if pool_tvl > 0 else 0
            
            pool = LiquidityPool(
                token_a=token_a,
                token_b=token_b,
                reserve_a=reserve_a,
                reserve_b=reserve_b,
                lp_token_supply=lp_supply,
                fee_percentage=fee,
                volume_24h=volume_24h,
                apy=apy
            )
            
            self.liquidity_pools.append(pool)
            
        logger.info(f"🏊 Created {len(self.liquidity_pools)} liquidity pools")
        
    def _get_token_price_usd(self, symbol: str) -> float:
        """Get token price in USD"""
        if symbol == "USDT":
            return 1.0
            
        for token_type, metrics in self.token_metrics.items():
            if metrics.symbol == symbol:
                return metrics.price_usd
                
        return 1.0  # Default fallback
        
    async def _setup_prediction_markets(self):
        """Setup prediction markets for Mana to Bitcoin"""
        
        # Create prediction markets for different timeframes
        markets = [
            {
                "question": "Будет ли MANA стоить 0.01 BTC к концу месяца?",
                "end_date": datetime.now() + timedelta(days=30),
                "max_payout": 10.0  # 10x max payout
            },
            {
                "question": "Достигнет ли MANA 0.001 BTC за неделю?",
                "end_date": datetime.now() + timedelta(days=7),
                "max_payout": 5.0   # 5x max payout
            },
            {
                "question": "Будет ли MANA дороже 0.0001 BTC завтра?",
                "end_date": datetime.now() + timedelta(days=1),
                "max_payout": 2.0   # 2x max payout
            }
        ]
        
        for i, market_data in enumerate(markets):
            market = PredictionMarket(
                market_id=f"MANA_BTC_PRED_{i+1}",
                question=market_data["question"],
                end_date=market_data["end_date"],
                total_volume=random.uniform(1000, 10000),
                yes_shares=random.uniform(400, 600),
                no_shares=random.uniform(400, 600),
                current_price=random.uniform(0.4, 0.6),
                max_payout=market_data["max_payout"],
                participants=random.randint(10, 100)
            )
            
            self.prediction_markets.append(market)
            
        logger.info(f"🔮 Created {len(self.prediction_markets)} prediction markets")
        
    async def _setup_revenue_streams(self):
        """Setup revenue stream calculations"""
        
        self.revenue_streams = {
            "predictions": {
                "base_cost_usd": 1.0,  # $1 per prediction
                "max_daily_cost_usd": 100.0,  # $100 max per day
                "volume_multiplier": 1.2  # 20% of prediction volume as revenue
            },
            "donations": {
                "average_donation_usd": 50.0,
                "donation_frequency": 0.1,  # 10% of users donate monthly
                "crypto_percentage": 0.3     # 30% in crypto
            },
            "education_tools": {
                "subscription_monthly_usd": 29.99,
                "adoption_rate": 0.15,       # 15% of users subscribe
                "retention_rate": 0.8        # 80% monthly retention
            },
            "tokenized_parenting": {
                "contract_value_usd": 5000.0,  # $5000 per 5-15 year contract
                "adoption_rate": 0.05,          # 5% of users
                "contract_duration_years": 10   # Average 10 years
            },
            "mortgage_insurance": {
                "discount_percentage": 0.02,    # 2% discount
                "average_mortgage_usd": 200000, # $200k mortgage
                "insurance_premium_usd": 2000,  # $2k annual premium
                "adoption_rate": 0.08           # 8% of users
            }
        }
        
        logger.info("💰 Revenue streams configured")
        
    async def simulate_user_growth(self, target_users: int = 10000, days: int = 365):
        """Simulate user growth from 1 to target_users over time"""
        
        logger.info(f"📈 Simulating growth from 1 to {target_users:,} users over {days} days")
        
        simulation_results = []
        current_users = 1
        
        for day in range(days):
            # Calculate growth rate based on current phase
            if current_users < 100:
                daily_growth_rate = 0.1  # 10% daily growth in bootstrap
                self.user_metrics.phase = MarketPhase.BOOTSTRAP
            elif current_users < 1000:
                daily_growth_rate = 0.05  # 5% daily growth in growth phase
                self.user_metrics.phase = MarketPhase.GROWTH
            elif current_users < 5000:
                daily_growth_rate = 0.03  # 3% daily growth in expansion
                self.user_metrics.phase = MarketPhase.EXPANSION
            else:
                daily_growth_rate = 0.015  # 1.5% daily growth in maturity
                self.user_metrics.phase = MarketPhase.MATURITY
                
            # Apply some randomness
            daily_growth_rate *= random.uniform(0.7, 1.3)
            
            # Calculate new users
            new_users = max(1, int(current_users * daily_growth_rate))
            current_users = min(current_users + new_users, target_users)
            
            # Update user metrics
            self.user_metrics.total_users = current_users
            self.user_metrics.active_users = int(current_users * self.user_metrics.retention_rate)
            self.user_metrics.daily_new_users = new_users
            
            # Calculate TVL growth
            self.user_metrics.total_tvl = current_users * self.user_metrics.avg_transaction_value * random.uniform(0.8, 1.2)
            
            # Update token prices based on user growth
            await self._update_prices_based_on_growth()
            
            # Calculate daily revenue
            daily_revenue = await self._calculate_daily_revenue()
            
            # Record simulation data
            day_result = {
                "day": day + 1,
                "users": current_users,
                "phase": self.user_metrics.phase.value,
                "tvl_usd": self.user_metrics.total_tvl,
                "tvl_rub": self.user_metrics.total_tvl * self.usd_to_rub,
                "daily_revenue_usd": daily_revenue["total_usd"],
                "daily_revenue_rub": daily_revenue["total_rub"],
                "token_prices": {
                    token_type.value: {
                        "usd": metrics.price_usd,
                        "rub": metrics.price_rub,
                        "market_cap_usd": metrics.market_cap_usd,
                        "market_cap_rub": metrics.market_cap_rub
                    }
                    for token_type, metrics in self.token_metrics.items()
                }
            }
            
            simulation_results.append(day_result)
            
            # Break if we've reached target
            if current_users >= target_users:
                break
                
        logger.info(f"✅ Simulation complete: reached {current_users:,} users")
        return simulation_results
        
    async def _update_prices_based_on_growth(self):
        """Update token prices based on user growth"""
        
        users = self.user_metrics.total_users
        tvl = self.user_metrics.total_tvl
        
        # Calculate growth multipliers
        if users < 100:
            price_multiplier = 1 + (users / 100) * 0.5  # Up to 50% increase
        elif users < 1000:
            price_multiplier = 1.5 + ((users - 100) / 900) * 2.0  # 50% to 250%
        elif users < 5000:
            price_multiplier = 3.5 + ((users - 1000) / 4000) * 5.0  # 250% to 750%
        else:
            price_multiplier = 8.5 + ((users - 5000) / 5000) * 10.0  # 750% to 1750%
            
        # Add some market volatility
        volatility = random.uniform(0.9, 1.1)
        price_multiplier *= volatility
        
        # Update each token price
        for token_type, initial_price in self.initial_prices.items():
            metrics = self.token_metrics[token_type]
            
            # Token-specific multipliers
            if token_type == TokenType.FMT:
                token_multiplier = price_multiplier * 1.2  # FMT leads the market
            elif token_type == TokenType.MANA:
                token_multiplier = price_multiplier * 1.0  # MANA follows market
            elif token_type == TokenType.PREDICTION:
                token_multiplier = price_multiplier * 1.5  # Prediction markets premium
            elif token_type == TokenType.EDUCATION:
                token_multiplier = price_multiplier * 0.8  # More stable utility token
            else:  # MORTGAGE
                token_multiplier = price_multiplier * 0.9  # Conservative growth
                
            # Calculate price change
            old_price = metrics.price_usd
            new_price = initial_price * token_multiplier
            price_change = ((new_price - old_price) / old_price) * 100 if old_price > 0 else 0
            
            # Update metrics
            metrics.price_usd = new_price
            metrics.price_rub = new_price * self.usd_to_rub
            metrics.market_cap_usd = new_price * metrics.circulating_supply
            metrics.market_cap_rub = metrics.market_cap_usd * self.usd_to_rub
            metrics.price_change_24h = price_change
            metrics.volume_24h_usd = tvl * random.uniform(0.1, 0.3)  # 10-30% of TVL
            metrics.liquidity_usd = tvl * random.uniform(0.2, 0.5)   # 20-50% of TVL
            
    async def _calculate_daily_revenue(self) -> Dict[str, float]:
        """Calculate daily revenue from all streams"""
        
        users = self.user_metrics.active_users
        revenue = {"total_usd": 0.0, "total_rub": 0.0}
        
        # 1. Prediction Market Revenue
        pred_revenue = await self._calculate_prediction_revenue(users)
        revenue["predictions_usd"] = pred_revenue
        revenue["total_usd"] += pred_revenue
        
        # 2. Donations Revenue
        donations_revenue = await self._calculate_donations_revenue(users)
        revenue["donations_usd"] = donations_revenue
        revenue["total_usd"] += donations_revenue
        
        # 3. Education Tools Revenue
        edu_revenue = await self._calculate_education_revenue(users)
        revenue["education_usd"] = edu_revenue
        revenue["total_usd"] += edu_revenue
        
        # 4. Tokenized Parenting Revenue
        parenting_revenue = await self._calculate_parenting_revenue(users)
        revenue["parenting_usd"] = parenting_revenue
        revenue["total_usd"] += parenting_revenue
        
        # 5. Mortgage & Insurance Revenue
        mortgage_revenue = await self._calculate_mortgage_revenue(users)
        revenue["mortgage_usd"] = mortgage_revenue
        revenue["total_usd"] += mortgage_revenue
        
        # Convert to rubles
        revenue["total_rub"] = revenue["total_usd"] * self.usd_to_rub
        
        return revenue
        
    async def _calculate_prediction_revenue(self, users: int) -> float:
        """Calculate revenue from prediction markets"""
        
        config = self.revenue_streams["predictions"]
        
        # Estimate daily predictions
        daily_predictions = users * 0.1  # 10% of users make predictions daily
        
        # Calculate revenue per prediction
        revenue_per_prediction = config["base_cost_usd"]
        
        # Apply volume multiplier
        daily_revenue = daily_predictions * revenue_per_prediction * config["volume_multiplier"]
        
        # Cap at maximum
        daily_revenue = min(daily_revenue, users * config["max_daily_cost_usd"])
        
        return daily_revenue
        
    async def _calculate_donations_revenue(self, users: int) -> float:
        """Calculate revenue from donations"""
        
        config = self.revenue_streams["donations"]
        
        # Monthly donors
        monthly_donors = users * config["donation_frequency"]
        daily_donors = monthly_donors / 30
        
        # Average donation
        daily_revenue = daily_donors * config["average_donation_usd"]
        
        return daily_revenue
        
    async def _calculate_education_revenue(self, users: int) -> float:
        """Calculate revenue from education subscriptions"""
        
        config = self.revenue_streams["education_tools"]
        
        # Subscribers
        subscribers = users * config["adoption_rate"]
        
        # Monthly revenue converted to daily
        monthly_revenue = subscribers * config["subscription_monthly_usd"]
        daily_revenue = monthly_revenue / 30
        
        return daily_revenue
        
    async def _calculate_parenting_revenue(self, users: int) -> float:
        """Calculate revenue from tokenized parenting contracts"""
        
        config = self.revenue_streams["tokenized_parenting"]
        
        # New contracts (assume 1% of adopters sign new contracts monthly)
        monthly_new_contracts = users * config["adoption_rate"] * 0.01
        daily_new_contracts = monthly_new_contracts / 30
        
        # Revenue per contract (annual payment)
        annual_contract_value = config["contract_value_usd"]
        daily_revenue = daily_new_contracts * (annual_contract_value / 365)
        
        return daily_revenue
        
    async def _calculate_mortgage_revenue(self, users: int) -> float:
        """Calculate revenue from mortgage & insurance partnerships"""
        
        config = self.revenue_streams["mortgage_insurance"]
        
        # Users with mortgage/insurance
        mortgage_users = users * config["adoption_rate"]
        
        # Monthly revenue from partnerships (assume 10% commission)
        monthly_mortgage_revenue = mortgage_users * (config["average_mortgage_usd"] * config["discount_percentage"] * 0.1) / 12
        monthly_insurance_revenue = mortgage_users * (config["insurance_premium_usd"] * 0.1) / 12
        
        daily_revenue = (monthly_mortgage_revenue + monthly_insurance_revenue) / 30
        
        return daily_revenue
        
    async def get_current_market_snapshot(self) -> Dict:
        """Get current market snapshot"""
        
        return {
            "timestamp": datetime.now().isoformat(),
            "user_metrics": {
                "total_users": self.user_metrics.total_users,
                "active_users": self.user_metrics.active_users,
                "phase": self.user_metrics.phase.value,
                "tvl_usd": self.user_metrics.total_tvl,
                "tvl_rub": self.user_metrics.total_tvl * self.usd_to_rub
            },
            "token_metrics": {
                token_type.value: {
                    "price_usd": metrics.price_usd,
                    "price_rub": metrics.price_rub,
                    "market_cap_usd": metrics.market_cap_usd,
                    "market_cap_rub": metrics.market_cap_rub,
                    "volume_24h_usd": metrics.volume_24h_usd,
                    "price_change_24h": metrics.price_change_24h,
                    "circulating_supply": metrics.circulating_supply
                }
                for token_type, metrics in self.token_metrics.items()
            },
            "liquidity_pools": [
                {
                    "pair": f"{pool.token_a}/{pool.token_b}",
                    "tvl_usd": pool.reserve_a * self._get_token_price_usd(pool.token_a) + 
                              pool.reserve_b * self._get_token_price_usd(pool.token_b),
                    "volume_24h": pool.volume_24h,
                    "apy": pool.apy,
                    "fee": pool.fee_percentage * 100
                }
                for pool in self.liquidity_pools
            ],
            "prediction_markets": [
                {
                    "id": market.market_id,
                    "question": market.question,
                    "current_price": market.current_price,
                    "total_volume": market.total_volume,
                    "participants": market.participants,
                    "max_payout": market.max_payout,
                    "days_left": (market.end_date - datetime.now()).days
                }
                for market in self.prediction_markets
            ]
        }
        
    async def calculate_prediction_pricing(self) -> Dict:
        """Calculate detailed prediction market pricing"""
        
        mana_price_usd = self.token_metrics[TokenType.MANA].price_usd
        mana_to_btc = mana_price_usd / self.btc_to_usd
        
        pricing = {
            "current_rates": {
                "mana_usd": mana_price_usd,
                "mana_rub": mana_price_usd * self.usd_to_rub,
                "mana_btc": mana_to_btc,
                "btc_usd": self.btc_to_usd
            },
            "prediction_costs": {
                "single_prediction_usd": self.revenue_streams["predictions"]["base_cost_usd"],
                "single_prediction_rub": self.revenue_streams["predictions"]["base_cost_usd"] * self.usd_to_rub,
                "daily_max_usd": self.revenue_streams["predictions"]["max_daily_cost_usd"],
                "daily_max_rub": self.revenue_streams["predictions"]["max_daily_cost_usd"] * self.usd_to_rub
            },
            "market_scenarios": []
        }
        
        # Calculate scenarios for different MANA/BTC targets
        btc_targets = [0.0001, 0.001, 0.01, 0.1]
        
        for target in btc_targets:
            target_mana_usd = target * self.btc_to_usd
            price_multiplier = target_mana_usd / mana_price_usd
            
            scenario = {
                "target_mana_btc": target,
                "target_mana_usd": target_mana_usd,
                "target_mana_rub": target_mana_usd * self.usd_to_rub,
                "price_increase_x": price_multiplier,
                "probability_estimate": max(0.01, min(0.99, 1.0 / price_multiplier)),
                "max_payout_x": min(10.0, price_multiplier),
                "recommended_bet_usd": min(100, 1000 / price_multiplier),
                "potential_profit_usd": min(1000, 1000 * (price_multiplier - 1))
            }
            
            pricing["market_scenarios"].append(scenario)
            
        return pricing
        
    async def simulate_trading_session(self, duration_hours: int = 24) -> List[Dict]:
        """Simulate a trading session with realistic price movements"""
        
        session_data = []
        intervals = duration_hours * 4  # 15-minute intervals
        
        for interval in range(intervals):
            timestamp = datetime.now() + timedelta(minutes=interval * 15)
            
            # Simulate trading activity
            for token_type, metrics in self.token_metrics.items():
                # Random price movement (±5%)
                price_change = random.uniform(-0.05, 0.05)
                
                # Apply market trends based on user activity
                if self.user_metrics.phase == MarketPhase.GROWTH:
                    price_change += 0.01  # Bullish bias
                elif self.user_metrics.phase == MarketPhase.MATURITY:
                    price_change *= 0.5   # Lower volatility
                    
                # Update price
                new_price = metrics.price_usd * (1 + price_change)
                metrics.price_usd = max(0.0001, new_price)  # Prevent negative prices
                metrics.price_rub = metrics.price_usd * self.usd_to_rub
                metrics.price_change_24h = price_change * 100
                
                # Update volume (simulate activity)
                volume_change = random.uniform(0.8, 1.2)
                metrics.volume_24h_usd *= volume_change
                
            # Record interval data
            interval_data = {
                "timestamp": timestamp.isoformat(),
                "interval": interval + 1,
                "prices": {
                    token_type.value: {
                        "usd": metrics.price_usd,
                        "rub": metrics.price_rub,
                        "change_pct": metrics.price_change_24h
                    }
                    for token_type, metrics in self.token_metrics.items()
                },
                "total_volume_usd": sum(m.volume_24h_usd for m in self.token_metrics.values()),
                "total_market_cap_usd": sum(m.market_cap_usd for m in self.token_metrics.values())
            }
            
            session_data.append(interval_data)
            
        return session_data
        
    async def generate_payout_report(self, users_milestones: List[int] = None) -> Dict:
        """Generate comprehensive payout report in rubles"""
        
        if users_milestones is None:
            users_milestones = [100, 500, 1000, 2500, 5000, 7500, 10000]
            
        report = {
            "report_date": datetime.now().isoformat(),
            "exchange_rate_usd_rub": self.usd_to_rub,
            "milestones": []
        }
        
        for users in users_milestones:
            # Temporarily set user count for calculations
            original_users = self.user_metrics.total_users
            self.user_metrics.total_users = users
            self.user_metrics.active_users = int(users * 0.8)
            
            # Update prices for this user count
            await self._update_prices_based_on_growth()
            
            # Calculate daily revenue
            daily_revenue = await self._calculate_daily_revenue()
            
            # Calculate monthly and yearly projections
            monthly_revenue = daily_revenue["total_usd"] * 30
            yearly_revenue = daily_revenue["total_usd"] * 365
            
            milestone_data = {
                "users": users,
                "phase": self._get_phase_for_users(users),
                "token_prices_rub": {
                    token_type.value: metrics.price_rub
                    for token_type, metrics in self.token_metrics.items()
                },
                "market_caps_rub": {
                    token_type.value: metrics.market_cap_rub
                    for token_type, metrics in self.token_metrics.items()
                },
                "revenue_projections_rub": {
                    "daily": daily_revenue["total_rub"],
                    "monthly": monthly_revenue * self.usd_to_rub,
                    "yearly": yearly_revenue * self.usd_to_rub
                },
                "revenue_breakdown_rub": {
                    "predictions": daily_revenue.get("predictions_usd", 0) * self.usd_to_rub * 30,
                    "donations": daily_revenue.get("donations_usd", 0) * self.usd_to_rub * 30,
                    "education": daily_revenue.get("education_usd", 0) * self.usd_to_rub * 30,
                    "parenting": daily_revenue.get("parenting_usd", 0) * self.usd_to_rub * 30,
                    "mortgage": daily_revenue.get("mortgage_usd", 0) * self.usd_to_rub * 30
                },
                "total_ecosystem_value_rub": sum(m.market_cap_rub for m in self.token_metrics.values())
            }
            
            report["milestones"].append(milestone_data)
            
        # Restore original user count
        self.user_metrics.total_users = original_users
        self.user_metrics.active_users = int(original_users * 0.8)
        await self._update_prices_based_on_growth()
        
        return report
        
    def _get_phase_for_users(self, users: int) -> str:
        """Get market phase for given user count"""
        if users < 100:
            return MarketPhase.BOOTSTRAP.value
        elif users < 1000:
            return MarketPhase.GROWTH.value
        elif users < 5000:
            return MarketPhase.EXPANSION.value
        else:
            return MarketPhase.MATURITY.value
