"""
Configuration module for Deriv Trading Bot
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Bot configuration settings"""
    
    def __init__(self):
        # API Credentials
        self.api_token = os.getenv('DERIV_API_TOKEN', 'YOUR_API_TOKEN_HERE')
        self.app_id = os.getenv('DERIV_APP_ID', '1089')  # Default demo app_id
        
        # Trading Parameters
        self.default_symbol = os.getenv('TRADING_SYMBOL', 'R_100')  # Volatility 100 Index
        self.strategy_name = os.getenv('STRATEGY', 'RSI_MA_Crossover')
        
        # Risk Management
        self.risk_percent = float(os.getenv('RISK_PERCENT', '0.02'))  # 2% per trade
        self.max_daily_loss_percent = float(os.getenv('MAX_DAILY_LOSS', '0.08'))  # 8%
        self.max_daily_profit_percent = float(os.getenv('MAX_DAILY_PROFIT', '0.10'))  # 10%
        self.soft_profit_target_percent = float(os.getenv('SOFT_PROFIT_TARGET', '0.08'))  # 8%
        self.min_stake = float(os.getenv('MIN_STAKE', '0.35'))
        self.max_stake = float(os.getenv('MAX_STAKE', '100.0'))
        
        # Trading Limits
        self.max_daily_trades = int(os.getenv('MAX_DAILY_TRADES', '8'))
        self.trade_cooldown = int(os.getenv('TRADE_COOLDOWN', '10'))  # seconds between trades
        
        # Trading Hours (24-hour format)
        self.trading_start_hour = int(os.getenv('TRADING_START_HOUR', '8'))
        self.trading_end_hour = int(os.getenv('TRADING_END_HOUR', '20'))
        
        # Strategy Parameters
        self.rsi_period = int(os.getenv('RSI_PERIOD', '14'))
        self.rsi_overbought = float(os.getenv('RSI_OVERBOUGHT', '70'))
        self.rsi_oversold = float(os.getenv('RSI_OVERSOLD', '30'))
        
        self.ma_fast_period = int(os.getenv('MA_FAST_PERIOD', '10'))
        self.ma_slow_period = int(os.getenv('MA_SLOW_PERIOD', '20'))
        
        self.bb_period = int(os.getenv('BB_PERIOD', '20'))
        self.bb_std = float(os.getenv('BB_STD', '2.0'))
        
        # Contract Parameters
        self.contract_duration = int(os.getenv('CONTRACT_DURATION', '5'))
        self.contract_duration_unit = os.getenv('CONTRACT_DURATION_UNIT', 'tick')  # tick, s, m, h, d
        
        # Advanced Features
        self.use_martingale = os.getenv('USE_MARTINGALE', 'false').lower() == 'true'
        self.martingale_multiplier = float(os.getenv('MARTINGALE_MULTIPLIER', '2.0'))
        self.max_martingale_steps = int(os.getenv('MAX_MARTINGALE_STEPS', '3'))
        
        self.pause_on_news = os.getenv('PAUSE_ON_NEWS', 'true').lower() == 'true'
        
    def validate(self):
        """Validate configuration values"""
        errors = []
        
        if self.risk_percent <= 0 or self.risk_percent > 0.1:
            errors.append("Risk percent must be between 0 and 10%")
        
        if self.max_daily_loss_percent <= 0 or self.max_daily_loss_percent > 0.5:
            errors.append("Max daily loss must be between 0 and 50%")
        
        if self.min_stake <= 0:
            errors.append("Min stake must be positive")
        
        if self.max_daily_trades <= 0:
            errors.append("Max daily trades must be positive")
        
        if self.trading_start_hour < 0 or self.trading_start_hour > 23:
            errors.append("Trading start hour must be between 0-23")
        
        if self.trading_end_hour < 0 or self.trading_end_hour > 23:
            errors.append("Trading end hour must be between 0-23")
        
        return errors
    
    def __str__(self):
        """String representation of config"""
        return f"""
Deriv Bot Configuration:
========================
API App ID: {self.app_id}
Symbol: {self.default_symbol}
Strategy: {self.strategy_name}

Risk Management:
- Risk per trade: {self.risk_percent * 100}%
- Max daily loss: {self.max_daily_loss_percent * 100}%
- Max daily profit: {self.max_daily_profit_percent * 100}%
- Min/Max stake: ${self.min_stake} / ${self.max_stake}

Trading Limits:
- Max trades per day: {self.max_daily_trades}
- Trading hours: {self.trading_start_hour}:00 - {self.trading_end_hour}:00

Strategy Parameters:
- RSI Period: {self.rsi_period}
- RSI Overbought/Oversold: {self.rsi_overbought}/{self.rsi_oversold}
- MA Fast/Slow: {self.ma_fast_period}/{self.ma_slow_period}
- Bollinger Bands: {self.bb_period} period, {self.bb_std} std dev

Contract:
- Duration: {self.contract_duration} {self.contract_duration_unit}
========================
"""
