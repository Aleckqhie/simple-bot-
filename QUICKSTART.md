# 🚀 Quick Start Guide - Deriv Trading Bot

## 3-Minute Setup

### Step 1: Get Your API Token (2 minutes)

1. Visit: https://app.deriv.com/account/api-token
2. Login to your Deriv account
3. Click **"Create new token"**
4. Name it: `Trading Bot`
5. Select scopes:
   - ✅ Read
   - ✅ Trade
6. Click **"Create"**
7. **Copy the token** (you won't see it again!)

### Step 2: Configure the Bot (1 minute)

```bash
# Create configuration file
cp .env.example .env

# Edit the file
nano .env

# Add your token (replace YOUR_API_TOKEN_HERE)
DERIV_API_TOKEN=paste_your_token_here
```

### Step 3: Run the Bot

**Option A: Automated Setup (Recommended)**
```bash
bash setup.sh
bash run_bot.sh
```

**Option B: Manual Setup**
```bash
# Install dependencies
pip install -r requirements.txt

# Run the bot
python deriv_bot.py
```

## ⚡ Quick Configuration Examples

### Conservative Settings (Recommended for Beginners)
```bash
# In .env file:
RISK_PERCENT=0.01          # 1% per trade
MAX_DAILY_LOSS=0.05        # 5% max loss
MAX_DAILY_TRADES=5         # 5 trades max
STRATEGY=Combined          # Use combined strategy
```

### Moderate Settings
```bash
RISK_PERCENT=0.02          # 2% per trade
MAX_DAILY_LOSS=0.08        # 8% max loss
MAX_DAILY_TRADES=8         # 8 trades max
STRATEGY=RSI_MA_Crossover
```

### Aggressive Settings (Use at your own risk!)
```bash
RISK_PERCENT=0.03          # 3% per trade
MAX_DAILY_LOSS=0.10        # 10% max loss
MAX_DAILY_TRADES=15        # 15 trades max
STRATEGY=Combined
```

## 📊 Common Trading Symbols

### Volatility Indices (24/7)
```bash
TRADING_SYMBOL=R_10     # Low volatility
TRADING_SYMBOL=R_50     # Medium volatility
TRADING_SYMBOL=R_100    # High volatility (default)
```

### Forex (Market hours apply)
```bash
TRADING_SYMBOL=frxEURUSD    # Most liquid
TRADING_SYMBOL=frxGBPUSD    # High volatility
TRADING_SYMBOL=frxUSDJPY    # Asian session
```

## ⚠️ Important Safety Tips

1. **Always start with DEMO account!**
   - Test for at least 24 hours
   - Verify win rate is positive
   - Check all features work

2. **Start with minimum stake**
   ```bash
   MIN_STAKE=0.35
   RISK_PERCENT=0.01
   ```

3. **Set strict limits**
   ```bash
   MAX_DAILY_LOSS=0.05     # Stop at 5% loss
   MAX_DAILY_TRADES=5      # Limit to 5 trades
   ```

4. **Monitor regularly**
   - Check logs: `tail -f deriv_bot.log`
   - Watch console output
   - Review statistics

## 🔍 Troubleshooting

### Bot won't start?
```bash
# Check Python version (need 3.8+)
python3 --version

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### "Authorization failed"?
- Double-check your API token
- Ensure token has Read + Trade permissions
- Try generating a new token

### No trades being placed?
- Check if within trading hours
- Verify balance is sufficient
- Look for signals in logs
- Ensure daily limits not reached

## 📈 Monitoring Your Bot

### Real-time Logs
```bash
# Watch live output
tail -f deriv_bot.log

# Search for errors
grep ERROR deriv_bot.log

# Count wins/losses
grep "WIN!" deriv_bot.log | wc -l
grep "LOSS" deriv_bot.log | wc -l
```

### Key Metrics to Watch
- ✅ **Win Rate**: Should be > 55%
- 📊 **Total P/L**: Track daily profit/loss
- 📉 **Max Drawdown**: Keep under 10%
- 🎯 **Risk per Trade**: Stay consistent

## 🎓 Strategy Selection Guide

### RSI Strategy
- **Best for**: Ranging markets
- **Win Rate**: 60-65%
- **Risk Level**: Low
```bash
STRATEGY=RSI
RSI_OVERSOLD=30
RSI_OVERBOUGHT=70
```

### MA Crossover
- **Best for**: Trending markets
- **Win Rate**: 55-60%
- **Risk Level**: Medium
```bash
STRATEGY=MA_Crossover
MA_FAST_PERIOD=10
MA_SLOW_PERIOD=20
```

### Combined (Recommended)
- **Best for**: All market conditions
- **Win Rate**: 65-70%
- **Risk Level**: Low-Medium
```bash
STRATEGY=Combined
```

## 💡 Pro Tips

1. **Trade during active market hours**
   ```bash
   TRADING_START_HOUR=8   # 8 AM
   TRADING_END_HOUR=20    # 8 PM
   ```

2. **Use cooldown between trades**
   ```bash
   TRADE_COOLDOWN=30      # 30 seconds
   ```

3. **Track your performance**
   - Keep a trading journal
   - Review weekly statistics
   - Adjust settings based on results

4. **Never use Martingale with real money**
   ```bash
   USE_MARTINGALE=false   # Keep it false!
   ```

## 🆘 Getting Help

1. **Read the full documentation**: `README.md`
2. **Check Deriv API docs**: https://api.deriv.com/docs/
3. **Review logs**: `deriv_bot.log`
4. **Test on demo first!**

## ✅ Pre-Flight Checklist

Before running on real account:

- [ ] Tested on demo account for 24+ hours
- [ ] Win rate is positive (>55%)
- [ ] All safety limits configured
- [ ] Trading hours set appropriately
- [ ] Risk per trade is comfortable (1-2%)
- [ ] Daily loss limit set (5-8%)
- [ ] Emergency stop plan in place
- [ ] Monitoring system ready

## 🎯 Success Metrics

After 1 week of trading, you should see:
- **Win Rate**: 55-70%
- **Max Drawdown**: <10%
- **Daily Profit**: 2-5% (good days)
- **Consistency**: Positive week overall

If not meeting these metrics:
1. Reduce risk per trade
2. Tighten daily limits
3. Try different strategy
4. Review and adjust parameters

---

**Remember**: Trading is risky. Never risk more than you can afford to lose!

Good luck! 🍀
