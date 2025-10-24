# 🤖 Deriv Trading Bot v2.1

An advanced automated trading bot for the Deriv platform with comprehensive risk management, technical analysis, and multiple trading strategies.

## ⚠️ Disclaimer

**IMPORTANT:** This bot is for educational purposes only. Trading involves substantial risk of loss. Never trade with money you cannot afford to lose. Always test thoroughly on a demo account before using real money.

## ✨ Features

### Core Features
- 🔌 **Real-time WebSocket API** connection to Deriv
- 📊 **Multiple Trading Strategies**:
  - RSI (Relative Strength Index)
  - Moving Average Crossover
  - Bollinger Bands Bounce
  - Combined Multi-Indicator Strategy
- 🛡️ **Advanced Risk Management**:
  - Configurable risk per trade (default 2%)
  - Daily loss limits (default 8%)
  - Daily profit targets (default 10%)
  - Maximum trades per day
  - Position sizing
- ⏰ **Trading Hours Control**
- 📈 **Real-time Statistics & Logging**
- 🎯 **Automated Trade Execution**

### Technical Indicators
- RSI (Relative Strength Index)
- SMA (Simple Moving Average)
- EMA (Exponential Moving Average)
- Bollinger Bands
- MACD (Moving Average Convergence Divergence)
- Stochastic Oscillator
- Trend Detection

## 📋 Requirements

- Python 3.8 or higher
- Deriv account (demo or real)
- Deriv API token

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the bot files
cd /workspace

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```bash
# Required: Get from https://app.deriv.com/account/api-token
DERIV_API_TOKEN=your_actual_token_here

# Optional: Use 1089 for demo
DERIV_APP_ID=1089
```

### 3. Getting Your API Token

1. Go to [Deriv API Token Page](https://app.deriv.com/account/api-token)
2. Log in to your Deriv account
3. Create a new token with these scopes:
   - ✅ Read
   - ✅ Trade
   - ✅ Payments (if using real account)
4. Copy the token to your `.env` file

### 4. Run the Bot

```bash
# Start the bot
python deriv_bot.py
```

## 📖 Configuration Options

### Risk Management

| Parameter | Default | Description |
|-----------|---------|-------------|
| `RISK_PERCENT` | 0.02 | Risk per trade (2% of balance) |
| `MAX_DAILY_LOSS` | 0.08 | Maximum daily loss (8%) |
| `MAX_DAILY_PROFIT` | 0.10 | Daily profit target (10%) |
| `MAX_DAILY_TRADES` | 8 | Maximum trades per day |
| `MIN_STAKE` | 0.35 | Minimum stake amount |

### Strategy Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `RSI_PERIOD` | 14 | RSI calculation period |
| `RSI_OVERBOUGHT` | 70 | RSI overbought threshold |
| `RSI_OVERSOLD` | 30 | RSI oversold threshold |
| `MA_FAST_PERIOD` | 10 | Fast moving average period |
| `MA_SLOW_PERIOD` | 20 | Slow moving average period |
| `BB_PERIOD` | 20 | Bollinger Bands period |
| `BB_STD` | 2.0 | Bollinger Bands std deviation |

### Trading Symbols

Choose from various assets:

**Volatility Indices:**
- `R_10` - Volatility 10 Index
- `R_25` - Volatility 25 Index
- `R_50` - Volatility 50 Index
- `R_75` - Volatility 75 Index
- `R_100` - Volatility 100 Index (default)

**Forex:**
- `frxEURUSD` - EUR/USD
- `frxGBPUSD` - GBP/USD
- `frxAUDUSD` - AUD/USD
- `frxUSDJPY` - USD/JPY

## 🎯 Trading Strategies

### 1. RSI Strategy
- Buys (CALL) when RSI < 30 (oversold)
- Sells (PUT) when RSI > 70 (overbought)
- Best for ranging markets

### 2. MA Crossover Strategy
- Buys when fast MA crosses above slow MA
- Sells when fast MA crosses below slow MA
- Best for trending markets

### 3. Bollinger Bands Strategy
- Buys when price touches lower band
- Sells when price touches upper band
- Best for ranging markets with volatility

### 4. Combined Strategy (Recommended)
- Uses all three strategies
- Requires 2/3 agreement for signal
- Most robust approach

## 📊 Bot Output

The bot provides real-time information:

```
╔════════════════════════════════════════════════════════════╗
║         🤖 DERIV TRADING BOT v2.1                         ║
╚════════════════════════════════════════════════════════════╝

📋 Configuration:
   • Risk per trade: 2.0%
   • Max daily loss: 8.0%
   • Max daily profit: 10.0%
   • Max trades: 8
   • Strategy: RSI_MA_Crossover
   • Symbol: R_100

═══════════════════════════════════════════════════════════
📊 TRADING STATISTICS
═══════════════════════════════════════════════════════════
💰 Current Balance: $100.00
📈 Total P/L: $5.50
📊 Total Trades: 10
✅ Wins: 7
❌ Losses: 3
🎯 Win Rate: 70.0%
📉 Max Drawdown: -2.50%
═══════════════════════════════════════════════════════════
```

## 🛡️ Safety Features

1. **Daily Loss Limit**: Automatically stops trading if daily loss limit is reached
2. **Daily Profit Target**: Stops or reduces trading after profit target
3. **Maximum Trades**: Limits number of trades per day
4. **Trading Hours**: Only trades during configured hours
5. **Position Sizing**: Calculates optimal stake based on account size
6. **Cooldown Period**: Prevents overtrading with cooldown between trades

## ⚙️ Advanced Features

### Martingale (Use with extreme caution!)

Enable in `.env`:
```bash
USE_MARTINGALE=true
MARTINGALE_MULTIPLIER=2.0
MAX_MARTINGALE_STEPS=3
```

⚠️ **Warning**: Martingale can lead to significant losses. Only use on demo accounts or with very small stakes.

## 📝 Logging

The bot maintains detailed logs in `deriv_bot.log`:
- All trades with timestamps
- Balance updates
- Strategy signals
- Risk management decisions
- Errors and warnings

## 🧪 Testing

**Always test on a demo account first!**

1. Create a demo account on Deriv
2. Get demo API token
3. Configure bot with demo credentials
4. Run for at least 24 hours to verify behavior
5. Monitor win rate, drawdown, and P/L

## 🔧 Troubleshooting

### "Authorization failed"
- Check your API token is correct
- Verify token has Read and Trade permissions
- Make sure account is not restricted

### "Insufficient balance"
- Check your account balance
- Reduce `RISK_PERCENT` or `MIN_STAKE`
- Ensure you have enough for minimum stake

### "Outside trading hours"
- Adjust `TRADING_START_HOUR` and `TRADING_END_HOUR`
- Or set to 0 and 23 for 24/7 trading

### Bot not placing trades
- Check if `MAX_DAILY_TRADES` reached
- Verify strategy is generating signals
- Check risk limits haven't been hit
- Review logs for details

## 📚 File Structure

```
/workspace/
├── deriv_bot.py          # Main bot application
├── config.py             # Configuration management
├── strategy.py           # Trading strategies & indicators
├── risk_manager.py       # Risk management module
├── requirements.txt      # Python dependencies
├── .env.example          # Example configuration
├── .env                  # Your configuration (create this)
├── README.md             # This file
├── master ai.xml         # Original XML bot config
└── deriv_bot.log         # Trading logs (created on run)
```

## 🤝 Support

For Deriv API documentation: https://api.deriv.com/

For Deriv platform: https://app.deriv.com/

## 📄 License

This project is for educational purposes only. Use at your own risk.

## 🎓 Learning Resources

- [Deriv API Documentation](https://api.deriv.com/docs/)
- [Technical Analysis Basics](https://www.investopedia.com/technical-analysis-4689657)
- [Risk Management in Trading](https://www.investopedia.com/articles/trading/09/risk-management.asp)

## 🚨 Final Warning

**Never trade with money you cannot afford to lose!**

Trading is risky and most traders lose money. This bot is a tool, not a guarantee of profits. Always:
- Start with a demo account
- Test thoroughly before using real money
- Use proper risk management
- Never risk more than 1-2% per trade
- Set strict daily loss limits
- Keep emotions out of trading
- Continuously monitor performance

Good luck and trade safely! 🍀
