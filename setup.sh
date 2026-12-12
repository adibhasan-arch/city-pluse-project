#!/usr/bin/env bash
set -e

echo "Initializing City Pulse Booking workspace..."
mkdir -p data scripts reports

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
pip install -r requirement.txt

echo "Setup complete!"
