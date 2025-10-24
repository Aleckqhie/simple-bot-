#!/bin/bash
# Quick start script for Deriv Bot

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "🤖 Starting Deriv Trading Bot..."
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ .env file not found!${NC}"
    echo ""
    echo "Please run setup first:"
    echo "  bash setup.sh"
    echo ""
    echo "Or create .env manually:"
    echo "  cp .env.example .env"
    echo "  nano .env"
    exit 1
fi

# Check if API token is configured
if grep -q "YOUR_API_TOKEN_HERE" .env; then
    echo -e "${RED}❌ API token not configured!${NC}"
    echo ""
    echo "Please edit .env and add your Deriv API token:"
    echo "  nano .env"
    echo ""
    echo "Get your token from: https://app.deriv.com/account/api-token"
    exit 1
fi

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo -e "${GREEN}✅ Activating virtual environment...${NC}"
    source venv/bin/activate
else
    echo -e "${YELLOW}⚠️  Virtual environment not found. Using system Python.${NC}"
    echo "   Run 'bash setup.sh' to create a virtual environment."
    echo ""
fi

# Check if dependencies are installed
if ! python -c "import websockets" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  Dependencies not installed. Installing now...${NC}"
    pip install -r requirements.txt
    echo ""
fi

echo -e "${GREEN}✅ Starting bot...${NC}"
echo ""
echo "Press Ctrl+C to stop the bot"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Run the bot
python deriv_bot.py

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "👋 Bot stopped"
