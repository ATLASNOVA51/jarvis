#!/bin/bash
# J.A.R.V.I.S macOS — Setup & Launch Script
# Run: bash setup.sh

set -e

echo ""
echo "╔══════════════════════════════════════╗"
echo "║     J.A.R.V.I.S  macOS Setup         ║"
echo "╚══════════════════════════════════════╝"
echo ""

# Xcode Command Line Tools check (required for PyAudio)
if ! xcode-select -p &>/dev/null; then
    echo "🔧 Installing Xcode Command Line Tools (may take a few minutes)..."
    xcode-select --install
    echo ""
    echo "⚠️  Click the 'Install' button in the popup window."
    echo "   Once it finishes, re-run this script: bash setup.sh"
    exit 0
else
    echo "✅ Xcode Command Line Tools installed"
fi

# Python version check
PYTHON=$(which python3)
VERSION=$($PYTHON --version 2>&1)
echo "✅ Python: $VERSION"

# PortAudio installation (required for PyAudio)
if ! command -v brew &>/dev/null; then
    echo ""
    echo "⚠️  Homebrew not found. Homebrew is the package manager for macOS."
    echo "   To install, paste this into your terminal:"
    echo ""
    echo '   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
    echo ""
    echo "   Once installation is done, re-run this script: bash setup.sh"
    exit 1
fi

if ! brew list portaudio &>/dev/null 2>&1; then
    echo "📦 Installing PortAudio..."
    brew install portaudio
else
    echo "✅ PortAudio already installed"
fi

# Make sure PyAudio can find portaudio headers
PORTAUDIO_PREFIX=$(brew --prefix portaudio 2>/dev/null || echo "")
if [ -n "$PORTAUDIO_PREFIX" ]; then
    export CFLAGS="-I$PORTAUDIO_PREFIX/include ${CFLAGS:-}"
    export LDFLAGS="-L$PORTAUDIO_PREFIX/lib ${LDFLAGS:-}"
fi

# Install Grift fonts
FONT_DIR="$(dirname "$0")/Fonts"
USER_FONTS="$HOME/Library/Fonts"
if [ -d "$FONT_DIR" ]; then
    echo "🔤 Installing Grift fonts..."
    cp "$FONT_DIR"/*.ttf "$USER_FONTS/"
    echo "✅ Fonts installed"
fi

# Virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    $PYTHON -m venv venv
fi

source venv/bin/activate

# Create API key file from example if missing
if [ ! -f "config/api_keys.json" ]; then
    cp config/api_keys.example.json config/api_keys.json
    echo "📝 config/api_keys.json created — enter your Gemini API key there"
fi

echo "📦 Installing packages..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo ""
echo "╔══════════════════════════════════════╗"
echo "║          Setup Complete!             ║"
echo "╚══════════════════════════════════════╝"
echo ""
echo "🚀 To launch JARVIS:"
echo "   source venv/bin/activate"
echo "   python main.py"
echo ""
echo "🎙️  Usage:"
echo "   • Say 'Jarvis' to give voice commands"
echo "   • Type in the text box and press Enter"
echo "   • Press F4 or ⌘M to mute the microphone"
echo ""

# Optional immediate start
read -p "Start now? (y/N): " choice
if [[ "$choice" == "y" || "$choice" == "Y" ]]; then
    python main.py
fi
