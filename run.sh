#!/bin/bash
# ─── FaceAttend Setup & Run Script ───────────────────────────────
echo ""
echo "  ╔═══════════════════════════════════════╗"
echo "  ║    FaceAttend - Setup & Launcher       ║"
echo "  ╚═══════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "  ✗ Python3 not found. Please install Python 3.8+"
    exit 1
fi

echo "  ✓ Python3 found: $(python3 --version)"

# Check pip
if ! command -v pip3 &>/dev/null; then
    echo "  ✗ pip3 not found."
    exit 1
fi

# Install system dependencies for dlib/face_recognition (Ubuntu/Debian)
if command -v apt-get &>/dev/null; then
    echo ""
    echo "  Installing system dependencies..."
    sudo apt-get install -y cmake build-essential libopenblas-dev liblapack-dev \
        libx11-dev libgtk-3-dev libboost-python-dev 2>/dev/null
fi

# Install Python requirements
echo ""
echo "  Installing Python packages (this may take a few minutes)..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "  ✗ Some packages failed to install."
    echo "  Tip: Try installing dlib manually first:"
    echo "       pip3 install cmake && pip3 install dlib"
    echo ""
fi

echo ""
echo "  ✓ Setup complete!"
echo ""
echo "  ─── Starting FaceAttend ─────────────────"
echo "  → Open your browser at: http://localhost:5000"
echo "  → Login: admin / admin123"
echo "  → Press Ctrl+C to stop"
echo "  ─────────────────────────────────────────"
echo ""

python3 app.py
