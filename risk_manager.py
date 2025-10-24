"""
Risk Management Module
Handles position sizing, drawdown limits, and risk controls
"""

import logging
from datetime import datetime, time
from typing import Dict

logger = logging.getLogger(__name__)


class RiskManager:
    """Risk management and position sizing"""
    
    def __init__(self, config):
        self.config = config
        self.daily_profit = 0
        self.daily_loss = 0
        self.trade_count_today = 0
        self.last_reset = datetime.now().date()
        self.martingale_step = 0
        self.consecutive_losses = 0
        
    def reset_daily_stats(self):
        """Reset daily statistics"""
        current_date = datetime.now().date()
        if current_date != self.last_reset:
            logger.info("📅 New trading day - resetting daily statistics")
            self.daily_profit = 0
            self.daily_loss = 0
            self.trade_count_today = 0
            self.martingale_step = 0
            self.consecutive_losses = 0
            self.last_reset = current_date
    
    def is_trading_hours(self) -> bool:
        """Check if current time is within trading hours"""
        current_hour = datetime.now().hour
        
        if self.config.trading_start_hour <= self.config.trading_end_hour:
            # Normal case: e.g., 8:00 - 20:00
            return self.config.trading_start_hour <= current_hour < self.config.trading_end_hour
        else:
            # Overnight case: e.g., 22:00 - 6:00
            return current_hour >= self.config.trading_start_hour or current_hour < self.config.trading_end_hour
    
    def can_trade(self, current_balance: float, starting_balance: float, 
                  stats: Dict, stake_amount: float) -> bool:
        """
        Check if trading is allowed based on risk limits
        
        Args:
            current_balance: Current account balance
            starting_balance: Starting balance for the day
            stats: Trading statistics
            stake_amount: Proposed stake amount
            
        Returns:
            True if trade is allowed, False otherwise
        """
        self.reset_daily_stats()
        
        # Check trading hours
        if not self.is_trading_hours():
            logger.warning(f"⏰ Outside trading hours ({self.config.trading_start_hour}:00 - {self.config.trading_end_hour}:00)")
            return False
        
        # Check max daily trades
        if self.trade_count_today >= self.config.max_daily_trades:
            logger.warning(f"🛑 Max daily trades reached ({self.config.max_daily_trades})")
            return False
        
        # Calculate daily P/L
        daily_pnl = current_balance - starting_balance
        daily_pnl_percent = (daily_pnl / starting_balance) * 100
        
        # Check max daily loss
        max_daily_loss = starting_balance * self.config.max_daily_loss_percent
        if daily_pnl <= -max_daily_loss:
            logger.warning(f"🛑 Max daily loss reached: ${daily_pnl:.2f} (Limit: -${max_daily_loss:.2f})")
            return False
        
        # Check max daily profit (hard stop)
        max_daily_profit = starting_balance * self.config.max_daily_profit_percent
        if daily_pnl >= max_daily_profit:
            logger.info(f"🎯 Max daily profit reached: ${daily_pnl:.2f} (Target: ${max_daily_profit:.2f})")
            return False
        
        # Check soft profit target (reduce position size)
        soft_profit_target = starting_balance * self.config.soft_profit_target_percent
        if daily_pnl >= soft_profit_target:
            logger.info(f"✅ Soft profit target reached: ${daily_pnl:.2f}")
            # Still allow trading but with reduced size
        
        # Check if balance is sufficient for stake
        if current_balance < stake_amount:
            logger.warning(f"💰 Insufficient balance: ${current_balance:.2f} < ${stake_amount:.2f}")
            return False
        
        # Check minimum stake
        if stake_amount < self.config.min_stake:
            logger.warning(f"⚠️ Stake too small: ${stake_amount:.2f} < ${self.config.min_stake:.2f}")
            return False
        
        # All checks passed
        return True
    
    def calculate_stake(self, current_balance: float, starting_balance: float) -> float:
        """
        Calculate optimal stake size based on risk parameters
        
        Args:
            current_balance: Current account balance
            starting_balance: Starting balance for the day
            
        Returns:
            Stake amount
        """
        # Base stake calculation (percentage of current balance)
        base_stake = current_balance * self.config.risk_percent
        
        # Apply martingale if enabled
        if self.config.use_martingale and self.martingale_step > 0:
            martingale_multiplier = self.config.martingale_multiplier ** self.martingale_step
            base_stake *= martingale_multiplier
            logger.info(f"📈 Martingale Step {self.martingale_step}: Stake multiplied by {martingale_multiplier:.1f}x")
        
        # Check soft profit target - reduce stake
        daily_pnl = current_balance - starting_balance
        soft_profit_target = starting_balance * self.config.soft_profit_target_percent
        
        if daily_pnl >= soft_profit_target:
            base_stake *= 0.5  # Reduce stake by 50% after soft target
            logger.info("📉 Soft target reached: Reducing stake size by 50%")
        
        # Ensure stake is within min/max bounds
        stake = max(self.config.min_stake, min(base_stake, self.config.max_stake))
        
        # Round to 2 decimal places
        stake = round(stake, 2)
        
        logger.info(f"💵 Calculated stake: ${stake:.2f} ({self.config.risk_percent * 100}% of ${current_balance:.2f})")
        
        return stake
    
    def record_trade_result(self, profit: float):
        """
        Record trade result and update martingale state
        
        Args:
            profit: Profit/loss from the trade
        """
        self.trade_count_today += 1
        
        if profit > 0:
            self.daily_profit += profit
            self.consecutive_losses = 0
            self.martingale_step = 0  # Reset martingale on win
            logger.info(f"✅ Win recorded. Consecutive losses reset.")
        else:
            self.daily_loss += abs(profit)
            self.consecutive_losses += 1
            
            # Increment martingale step if enabled
            if self.config.use_martingale and self.martingale_step < self.config.max_martingale_steps:
                self.martingale_step += 1
                logger.info(f"❌ Loss recorded. Consecutive losses: {self.consecutive_losses}, Martingale step: {self.martingale_step}")
            else:
                logger.info(f"❌ Loss recorded. Consecutive losses: {self.consecutive_losses}")
    
    def get_risk_metrics(self, current_balance: float, starting_balance: float) -> Dict:
        """
        Get current risk metrics
        
        Args:
            current_balance: Current account balance
            starting_balance: Starting balance
            
        Returns:
            Dictionary of risk metrics
        """
        daily_pnl = current_balance - starting_balance
        daily_pnl_percent = (daily_pnl / starting_balance * 100) if starting_balance > 0 else 0
        
        max_daily_loss = starting_balance * self.config.max_daily_loss_percent
        max_daily_profit = starting_balance * self.config.max_daily_profit_percent
        
        loss_limit_used = (abs(daily_pnl) / max_daily_loss * 100) if daily_pnl < 0 else 0
        profit_limit_used = (daily_pnl / max_daily_profit * 100) if daily_pnl > 0 else 0
        
        return {
            'daily_pnl': daily_pnl,
            'daily_pnl_percent': daily_pnl_percent,
            'trade_count': self.trade_count_today,
            'trades_remaining': self.config.max_daily_trades - self.trade_count_today,
            'loss_limit_used': loss_limit_used,
            'profit_limit_used': profit_limit_used,
            'consecutive_losses': self.consecutive_losses,
            'martingale_step': self.martingale_step,
            'is_trading_hours': self.is_trading_hours()
        }
    
    def print_risk_status(self, current_balance: float, starting_balance: float):
        """Print current risk management status"""
        metrics = self.get_risk_metrics(current_balance, starting_balance)
        
        logger.info("━" * 60)
        logger.info("🛡️  RISK MANAGEMENT STATUS")
        logger.info("━" * 60)
        logger.info(f"📊 Daily P/L: ${metrics['daily_pnl']:.2f} ({metrics['daily_pnl_percent']:.2f}%)")
        logger.info(f"📈 Trades Today: {metrics['trade_count']} / {self.config.max_daily_trades}")
        logger.info(f"⏰ Trading Hours: {'✅ Active' if metrics['is_trading_hours'] else '❌ Closed'}")
        
        if metrics['loss_limit_used'] > 0:
            logger.info(f"⚠️  Loss Limit Used: {metrics['loss_limit_used']:.1f}%")
        if metrics['profit_limit_used'] > 0:
            logger.info(f"✅ Profit Limit Used: {metrics['profit_limit_used']:.1f}%")
        
        if self.config.use_martingale:
            logger.info(f"🎲 Martingale: Step {metrics['martingale_step']} / {self.config.max_martingale_steps}")
            logger.info(f"📉 Consecutive Losses: {metrics['consecutive_losses']}")
        
        logger.info("━" * 60)
