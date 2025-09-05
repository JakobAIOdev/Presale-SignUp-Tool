#!/bin/bash

echo "===== The Weeknd Presale Signup Tool Installer ====="

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi
echo "✅ Python 3 is installed."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Failed to create virtual environment."
        exit 1
    fi
    echo "✅ Virtual environment created."
else
    echo "✅ Virtual environment already exists."
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "❌ Failed to activate virtual environment."
    exit 1
fi
echo "✅ Virtual environment activated."

# Install required packages
echo "Installing required packages..."
pip install requests "rich>=13.0.0" importlib-metadata
if [ $? -ne 0 ]; then
    echo "❌ Failed to install required packages."
    exit 1
fi
echo "✅ Required packages installed."

# Make script executable
echo "Making presale script executable..."
chmod +x presale.py
if [ $? -ne 0 ]; then
    echo "❌ Failed to make presale script executable."
    exit 1
fi
echo "✅ Presale script is now executable."

# Create launcher script
echo "Creating launcher script..."
cat > run-presale.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python presale.py "$@"
EOF

chmod +x run-presale.sh
if [ $? -ne 0 ]; then
    echo "❌ Failed to create launcher script."
    exit 1
fi
echo "✅ Launcher script created."

echo
echo "===== Installation Complete ====="
echo "To run the tool: ./run-presale.sh"
echo "For help: ./run-presale.sh --help"
