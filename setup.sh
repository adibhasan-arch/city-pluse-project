#!/usr/bin/env bash
set -e

echo "Initializing City Pulse Booking workspace..."
mkdir -p data scripts

if [ ! -d ".venv" ]; then
    python -m venv .venv
    echo "Virtual environment created at .venv"
fi

# Works on Windows (Git Bash) and Mac/Linux
if [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    source .venv/bin/activate
fi

python -m pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete!"