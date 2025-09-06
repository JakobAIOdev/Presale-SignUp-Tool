#!/bin/bash
cd "$(dirname "$0")"

setup_dependencies() {
    echo "Setting up dependencies..."
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    pip install rich requests importlib-metadata
    echo "Dependencies installed successfully!"
}

if [ ! -d "venv" ]; then
    echo "First run - creating virtual environment..."
    setup_dependencies
elif [ ! -d "venv/lib/python3.9/site-packages/rich" ] && [ ! -d "venv/lib/python3.10/site-packages/rich" ] && [ ! -d "venv/lib/python3.11/site-packages/rich" ]; then
    echo "Rich library missing - installing dependencies..."
    setup_dependencies
fi

source venv/bin/activate
python presale.py "$@"
