"""
Trading strategy module with technical indicators
"""

import numpy as np
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)


class TradingStrategy:
    """Technical analysis and trading signal generation"""
    
    def __init__(self, config):
        self.config = config
        self.last_signal = None
        self.signal_count = {'CALL': 0, 'PUT': 0, 'HOLD': 0}
        
    def calculate_sma(self, data: List[float], period: int) -> Optional[float]:
        """Calculate Simple Moving Average"""
        if len(data) < period:
            return None
        return np.mean(data[-period:])
    
    def calculate_ema(self, data: List[float], period: int) -> Optional[float]:
        """Calculate Exponential Moving Average"""
        if len(data) < period:
            return None
        
        ema = [sum(data[:period]) / period]
        multiplier = 2 / (period + 1)
        
        for price in data[period:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])
        
        return ema[-1]
    
    def calculate_rsi(self, data: List[float], period: int = 14) -> Optional[float]:
        """Calculate Relative Strength Index"""
        if len(data) < period + 1:
            return None
        
        # Calculate price changes
        deltas = np.diff(data)
        
        # Separate gains and losses
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        # Calculate average gains and losses
        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])
        
        if avg_loss == 0:
            return 100
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def calculate_bollinger_bands(self, data: List[float], period: int = 20, 
                                  std_dev: float = 2.0) -> Optional[tuple]:
        """Calculate Bollinger Bands"""
        if len(data) < period:
            return None
        
        sma = self.calculate_sma(data, period)
        std = np.std(data[-period:])
        
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        
        return lower_band, sma, upper_band
    
    def calculate_macd(self, data: List[float], fast: int = 12, 
                      slow: int = 26, signal: int = 9) -> Optional[tuple]:
        """Calculate MACD (Moving Average Convergence Divergence)"""
        if len(data) < slow:
            return None
        
        ema_fast = self.calculate_ema(data, fast)
        ema_slow = self.calculate_ema(data, slow)
        
        macd_line = ema_fast - ema_slow
        
        # For simplicity, using SMA instead of EMA for signal line
        macd_history = []
        for i in range(slow, len(data)):
            ema_f = self.calculate_ema(data[:i+1], fast)
            ema_s = self.calculate_ema(data[:i+1], slow)
            macd_history.append(ema_f - ema_s)
        
        if len(macd_history) < signal:
            return macd_line, 0, macd_line
        
        signal_line = np.mean(macd_history[-signal:])
        histogram = macd_line - signal_line
        
        return macd_line, signal_line, histogram
    
    def calculate_stochastic(self, high: List[float], low: List[float], 
                            close: List[float], period: int = 14) -> Optional[tuple]:
        """Calculate Stochastic Oscillator"""
        if len(close) < period:
            return None
        
        highest_high = max(high[-period:])
        lowest_low = min(low[-period:])
        
        if highest_high == lowest_low:
            return 50, 50
        
        k = ((close[-1] - lowest_low) / (highest_high - lowest_low)) * 100
        
        # Calculate %D (3-period SMA of %K)
        # For simplicity, we'll just return %K
        d = k
        
        return k, d
    
    def detect_trend(self, data: List[float]) -> str:
        """Detect market trend"""
        if len(data) < 50:
            return "UNKNOWN"
        
        # Use 20 and 50 period moving averages
        ma_20 = self.calculate_sma(data, 20)
        ma_50 = self.calculate_sma(data, 50)
        
        if ma_20 is None or ma_50 is None:
            return "UNKNOWN"
        
        # Uptrend if short MA > long MA
        if ma_20 > ma_50 * 1.01:  # 1% buffer
            return "UPTREND"
        elif ma_20 < ma_50 * 0.99:
            return "DOWNTREND"
        else:
            return "RANGING"
    
    def rsi_strategy(self, data: List[float]) -> str:
        """RSI-based trading signal"""
        rsi = self.calculate_rsi(data, self.config.rsi_period)
        
        if rsi is None:
            return "HOLD"
        
        if rsi < self.config.rsi_oversold:
            return "CALL"  # Oversold - expect bounce up
        elif rsi > self.config.rsi_overbought:
            return "PUT"  # Overbought - expect pullback
        else:
            return "HOLD"
    
    def ma_crossover_strategy(self, data: List[float]) -> str:
        """Moving Average Crossover strategy"""
        ma_fast = self.calculate_sma(data, self.config.ma_fast_period)
        ma_slow = self.calculate_sma(data, self.config.ma_slow_period)
        
        if ma_fast is None or ma_slow is None:
            return "HOLD"
        
        current_price = data[-1]
        
        # Golden Cross (bullish)
        if ma_fast > ma_slow and current_price > ma_fast:
            return "CALL"
        # Death Cross (bearish)
        elif ma_fast < ma_slow and current_price < ma_fast:
            return "PUT"
        else:
            return "HOLD"
    
    def bollinger_bounce_strategy(self, data: List[float]) -> str:
        """Bollinger Bands bounce strategy"""
        bb = self.calculate_bollinger_bands(data, self.config.bb_period, self.config.bb_std)
        
        if bb is None:
            return "HOLD"
        
        lower_band, middle_band, upper_band = bb
        current_price = data[-1]
        
        # Price near lower band - expect bounce up
        if current_price <= lower_band * 1.002:  # 0.2% buffer
            return "CALL"
        # Price near upper band - expect pullback
        elif current_price >= upper_band * 0.998:
            return "PUT"
        else:
            return "HOLD"
    
    def combined_strategy(self, data: List[float]) -> str:
        """Combined strategy using multiple indicators"""
        if len(data) < 50:
            return "HOLD"
        
        # Get signals from different strategies
        rsi_signal = self.rsi_strategy(data)
        ma_signal = self.ma_crossover_strategy(data)
        bb_signal = self.bollinger_bounce_strategy(data)
        
        # Count votes
        call_votes = sum([1 for s in [rsi_signal, ma_signal, bb_signal] if s == "CALL"])
        put_votes = sum([1 for s in [rsi_signal, ma_signal, bb_signal] if s == "PUT"])
        
        # Need at least 2/3 agreement
        if call_votes >= 2:
            logger.info(f"📊 Signal: CALL (RSI: {rsi_signal}, MA: {ma_signal}, BB: {bb_signal})")
            return "CALL"
        elif put_votes >= 2:
            logger.info(f"📊 Signal: PUT (RSI: {rsi_signal}, MA: {ma_signal}, BB: {bb_signal})")
            return "PUT"
        else:
            return "HOLD"
    
    def analyze(self, data: List[float]) -> str:
        """
        Main analysis function - returns trading signal
        
        Args:
            data: List of price data
            
        Returns:
            'CALL', 'PUT', or 'HOLD'
        """
        if len(data) < 50:
            return "HOLD"
        
        # Use combined strategy
        signal = self.combined_strategy(data)
        
        # Anti-spam: don't repeat same signal too quickly
        if signal == self.last_signal and signal != "HOLD":
            return "HOLD"
        
        self.last_signal = signal
        self.signal_count[signal] += 1
        
        return signal
    
    def get_statistics(self) -> dict:
        """Get strategy statistics"""
        total = sum(self.signal_count.values())
        return {
            'total_signals': total,
            'call_signals': self.signal_count['CALL'],
            'put_signals': self.signal_count['PUT'],
            'hold_signals': self.signal_count['HOLD'],
            'call_percent': (self.signal_count['CALL'] / total * 100) if total > 0 else 0,
            'put_percent': (self.signal_count['PUT'] / total * 100) if total > 0 else 0,
        }
