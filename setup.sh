#!/bin/bash

# Ubuntu System Auto-Updater Setup Script
# This script automates the setup process

set -e  # Exit on error

echo "=========================================="
echo "Ubuntu System Auto-Updater Setup"
echo "=========================================="
echo ""

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "[1/5] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3 first: sudo apt-get install python3 python3-pip"
    exit 1
fi
PYTHON_PATH=$(command -v python3)
echo "✓ Found Python 3 at: $PYTHON_PATH"
echo ""

echo "[2/5] Checking Python dependencies..."
if "$PYTHON_PATH" -c "import dotenv" &> /dev/null; then
    echo "✓ python-dotenv is already installed"
else
    if ! pip3 install -r requirements.txt; then
        echo "⚠️  pip3 install failed (PEP 668 externally-managed environment?)."
        echo "Trying apt package python3-dotenv or --user..."
        if command -v apt-get &> /dev/null; then
            echo "Install via apt with: sudo apt-get install -y python3-dotenv"
        fi
        exit 1
    fi
    echo "✓ Dependencies installed"
fi
echo ""

echo "[3/5] Creating .env if missing and setting permissions..."
if [ ! -f .env ]; then
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "✓ Created .env from .env.example"
    else
        echo "SUDO_PASSWORD=your_sudo_password_here" > .env
        echo "✓ Created template .env"
    fi
fi
chmod +x updater.py
chmod 600 .env
echo "✓ Permissions set correctly"
echo ""

echo "[4/5] Checking .env configuration..."
if grep -q "your_sudo_password_here" .env; then
    echo "⚠️  WARNING: .env still has placeholder password!"
    echo "Please edit .env and replace 'your_sudo_password_here' with your actual sudo password"
    read -p "Edit .env now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        "${EDITOR:-nano}" .env
    fi
else
    echo "✓ .env appears to be configured"
fi
echo ""

echo "[5/5] Testing the script (dry run)..."
echo "Running: $PYTHON_PATH updater.py --test"
if "$PYTHON_PATH" updater.py --test; then
    echo "✓ Script dry-run test completed"
else
    echo "⚠️  Script test failed. Check configuration."
fi
echo ""

echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps to enable automatic execution:"
echo ""
echo "1. Open crontab editor:"
echo "   crontab -e"
echo ""
echo "2. Add this line to run at 3:00 AM every day:"
echo "   0 3 * * * $PYTHON_PATH $SCRIPT_DIR/updater.py"
echo ""
echo "3. To view your cron jobs anytime, run:"
echo "   crontab -l"
echo ""
echo "4. To check logs after execution:"
echo "   tail -f $SCRIPT_DIR/update.log"
echo ""
echo "For more information, see README.md"
