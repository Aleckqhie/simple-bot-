#!/usr/bin/env python3
"""
Deriv Trading Bot - Automated Trading System
Version: 2.1
Author: AI Trading Assistant
Description: Advanced trading bot for Deriv platform with risk management
"""

import asyncio
import json
import logging
import sys
from datetime import datetime
from typing import Dict, Optional, List
import websockets
from config import Config
from strategy import TradingStrategy
from risk_manager import RiskManager

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('deriv_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class DerivBot:
    """Main Deriv Trading Bot class"""
    
    def __init__(self, app_id: str, api_token: str):
        """
        Initialize the Deriv Bot
        
        Args:
            app_id: Deriv API App ID
            api_token: Deriv API Token
        """
        self.app_id = app_id
        self.api_token = api_token
        self.ws_url = f"wss://ws.derivws.com/websockets/v3?app_id={app_id}"
        self.ws = None
        self.is_connected = False
        self.is_authorized = False
        
        # Initialize components
        self.config = Config()
        self.strategy = TradingStrategy(self.config)
        self.risk_manager = RiskManager(self.config)
        
        # Trading state
        self.balance = 0
        self.starting_balance = 0
        self.positions = []
        self.trade_history = []
        self.is_trading = False
        
        # Statistics
        self.stats = {
            'total_trades': 0,
            'wins': 0,
            'losses': 0,
            'total_profit': 0,
            'current_drawdown': 0,
            'max_drawdown': 0
        }
        
    async def connect(self):
        """Establish WebSocket connection to Deriv API"""
        try:
            logger.info("Connecting to Deriv WebSocket API...")
            self.ws = await websockets.connect(self.ws_url)
            self.is_connected = True
            logger.info("✅ Connected successfully!")
            return True
        except Exception as e:
            logger.error(f"❌ Connection failed: {e}")
            return False
    
    async def authorize(self):
        """Authorize with API token"""
        try:
            auth_request = {
                "authorize": self.api_token
            }
            await self.ws.send(json.dumps(auth_request))
            response = await self.ws.recv()
            data = json.loads(response)
            
            if 'error' in data:
                logger.error(f"❌ Authorization failed: {data['error']['message']}")
                return False
            
            if 'authorize' in data:
                self.is_authorized = True
                logger.info(f"✅ Authorized! Account: {data['authorize']['loginid']}")
                logger.info(f"💰 Balance: {data['authorize']['balance']} {data['authorize']['currency']}")
                self.balance = float(data['authorize']['balance'])
                self.starting_balance = self.balance
                return True
                
        except Exception as e:
            logger.error(f"❌ Authorization error: {e}")
            return False
    
    async def get_balance(self):
        """Get current account balance"""
        try:
            balance_request = {"balance": 1, "subscribe": 1}
            await self.ws.send(json.dumps(balance_request))
            response = await self.ws.recv()
            data = json.loads(response)
            
            if 'balance' in data:
                self.balance = float(data['balance']['balance'])
                return self.balance
        except Exception as e:
            logger.error(f"Error getting balance: {e}")
            return None
    
    async def get_ticks(self, symbol: str):
        """Subscribe to tick stream for a symbol"""
        try:
            tick_request = {
                "ticks": symbol,
                "subscribe": 1
            }
            await self.ws.send(json.dumps(tick_request))
        except Exception as e:
            logger.error(f"Error subscribing to ticks: {e}")
    
    async def get_candles(self, symbol: str, interval: int = 60, count: int = 100):
        """
        Get candlestick data
        
        Args:
            symbol: Trading symbol (e.g., 'R_100', 'frxEURUSD')
            interval: Candle interval in seconds
            count: Number of candles to fetch
        """
        try:
            candles_request = {
                "ticks_history": symbol,
                "adjust_start_time": 1,
                "count": count,
                "end": "latest",
                "start": 1,
                "style": "candles",
                "granularity": interval
            }
            await self.ws.send(json.dumps(candles_request))
            response = await self.ws.recv()
            data = json.loads(response)
            
            if 'candles' in data:
                return data['candles']
            return None
        except Exception as e:
            logger.error(f"Error getting candles: {e}")
            return None
    
    async def place_trade(self, symbol: str, trade_type: str, amount: float, 
                         duration: int = 5, duration_unit: str = 'tick'):
        """
        Place a trade
        
        Args:
            symbol: Trading symbol
            trade_type: 'CALL' or 'PUT'
            amount: Stake amount
            duration: Contract duration
            duration_unit: 'tick', 's', 'm', 'h', 'd'
        """
        try:
            # Check risk limits
            if not self.risk_manager.can_trade(self.balance, self.starting_balance, 
                                               self.stats, amount):
                logger.warning("⚠️ Trade rejected by risk manager")
                return None
            
            trade_request = {
                "buy": 1,
                "price": amount,
                "parameters": {
                    "contract_type": trade_type,
                    "symbol": symbol,
                    "duration": duration,
                    "duration_unit": duration_unit,
                    "basis": "stake",
                    "amount": amount
                }
            }
            
            logger.info(f"📤 Placing {trade_type} trade: {symbol} | Stake: ${amount}")
            await self.ws.send(json.dumps(trade_request))
            response = await self.ws.recv()
            data = json.loads(response)
            
            if 'error' in data:
                logger.error(f"❌ Trade failed: {data['error']['message']}")
                return None
            
            if 'buy' in data:
                contract_id = data['buy']['contract_id']
                logger.info(f"✅ Trade placed! Contract ID: {contract_id}")
                self.stats['total_trades'] += 1
                return contract_id
                
        except Exception as e:
            logger.error(f"Error placing trade: {e}")
            return None
    
    async def monitor_contract(self, contract_id: str):
        """Monitor a contract until it closes"""
        try:
            proposal_request = {
                "proposal_open_contract": 1,
                "contract_id": contract_id,
                "subscribe": 1
            }
            await self.ws.send(json.dumps(proposal_request))
            
            while True:
                response = await self.ws.recv()
                data = json.loads(response)
                
                if 'proposal_open_contract' in data:
                    contract = data['proposal_open_contract']
                    
                    # Check if contract is closed
                    if contract.get('is_sold') or contract.get('status') == 'sold':
                        profit = float(contract.get('profit', 0))
                        
                        if profit > 0:
                            logger.info(f"🎉 WIN! Profit: ${profit:.2f}")
                            self.stats['wins'] += 1
                        else:
                            logger.info(f"❌ LOSS! Loss: ${profit:.2f}")
                            self.stats['losses'] += 1
                        
                        self.stats['total_profit'] += profit
                        
                        # Update balance
                        await self.get_balance()
                        
                        # Calculate drawdown
                        current_drawdown = (self.balance - self.starting_balance) / self.starting_balance
                        self.stats['current_drawdown'] = current_drawdown
                        if current_drawdown < self.stats['max_drawdown']:
                            self.stats['max_drawdown'] = current_drawdown
                        
                        # Print statistics
                        self.print_stats()
                        
                        return profit
                        
        except Exception as e:
            logger.error(f"Error monitoring contract: {e}")
            return None
    
    async def trading_loop(self, symbol: str = "R_100"):
        """
        Main trading loop
        
        Args:
            symbol: Trading symbol (default: Volatility 100 Index)
        """
        self.is_trading = True
        logger.info(f"🚀 Starting trading loop for {symbol}")
        
        # Subscribe to ticks
        await self.get_ticks(symbol)
        
        tick_buffer = []
        
        try:
            while self.is_trading:
                response = await self.ws.recv()
                data = json.loads(response)
                
                # Handle tick data
                if 'tick' in data:
                    tick = data['tick']
                    price = float(tick['quote'])
                    tick_buffer.append(price)
                    
                    # Keep last 100 ticks
                    if len(tick_buffer) > 100:
                        tick_buffer.pop(0)
                    
                    # Need minimum data for strategy
                    if len(tick_buffer) < 50:
                        continue
                    
                    # Analyze market and get signal
                    signal = self.strategy.analyze(tick_buffer)
                    
                    if signal in ['CALL', 'PUT']:
                        # Calculate stake size
                        stake = self.risk_manager.calculate_stake(
                            self.balance, 
                            self.starting_balance
                        )
                        
                        # Place trade
                        contract_id = await self.place_trade(
                            symbol, 
                            signal, 
                            stake,
                            duration=5,
                            duration_unit='tick'
                        )
                        
                        if contract_id:
                            # Monitor contract
                            await self.monitor_contract(contract_id)
                            
                            # Wait before next trade
                            await asyncio.sleep(self.config.trade_cooldown)
                
        except Exception as e:
            logger.error(f"Error in trading loop: {e}")
        finally:
            self.is_trading = False
    
    def print_stats(self):
        """Print trading statistics"""
        win_rate = (self.stats['wins'] / self.stats['total_trades'] * 100) if self.stats['total_trades'] > 0 else 0
        
        logger.info("═" * 60)
        logger.info("📊 TRADING STATISTICS")
        logger.info("═" * 60)
        logger.info(f"💰 Current Balance: ${self.balance:.2f}")
        logger.info(f"📈 Total P/L: ${self.stats['total_profit']:.2f}")
        logger.info(f"📊 Total Trades: {self.stats['total_trades']}")
        logger.info(f"✅ Wins: {self.stats['wins']}")
        logger.info(f"❌ Losses: {self.stats['losses']}")
        logger.info(f"🎯 Win Rate: {win_rate:.1f}%")
        logger.info(f"📉 Max Drawdown: {self.stats['max_drawdown']*100:.2f}%")
        logger.info("═" * 60)
    
    def print_banner(self):
        """Print startup banner"""
        banner = """
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║         🤖 DERIV TRADING BOT v2.1                         ║
║                                                            ║
║         Advanced Automated Trading System                  ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝

📋 Configuration:
   • Risk per trade: {risk_percent}%
   • Max daily loss: {max_loss}%
   • Max daily profit: {max_profit}%
   • Max trades: {max_trades}
   • Strategy: {strategy}
   • Symbol: {symbol}

⚙️  Initialization complete. Connecting to Deriv API...
""".format(
            risk_percent=self.config.risk_percent * 100,
            max_loss=self.config.max_daily_loss_percent * 100,
            max_profit=self.config.max_daily_profit_percent * 100,
            max_trades=self.config.max_daily_trades,
            strategy=self.config.strategy_name,
            symbol=self.config.default_symbol
        )
        print(banner)
    
    async def run(self):
        """Run the bot"""
        try:
            # Print banner
            self.print_banner()
            
            # Connect and authorize
            if not await self.connect():
                return
            
            if not await self.authorize():
                return
            
            # Get initial balance
            await self.get_balance()
            
            logger.info("🚀 Bot is now running!")
            logger.info("Press Ctrl+C to stop")
            
            # Start trading
            await self.trading_loop(self.config.default_symbol)
            
        except KeyboardInterrupt:
            logger.info("\n⏹️  Stopping bot...")
            self.is_trading = False
            self.print_stats()
        except Exception as e:
            logger.error(f"Fatal error: {e}")
        finally:
            if self.ws:
                await self.ws.close()
            logger.info("👋 Bot stopped. Goodbye!")


async def main():
    """Main entry point"""
    try:
        # Load configuration
        config = Config()
        
        # Check if credentials are set
        if not config.api_token or config.api_token == "YOUR_API_TOKEN_HERE":
            logger.error("❌ Please set your API credentials in .env file")
            logger.info("Create a .env file with:")
            logger.info("DERIV_API_TOKEN=your_token_here")
            logger.info("DERIV_APP_ID=your_app_id_here")
            return
        
        # Create and run bot
        bot = DerivBot(config.app_id, config.api_token)
        await bot.run()
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")


if __name__ == "__main__":
    asyncio.run(main())
