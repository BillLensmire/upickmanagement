#!/bin/bash

# set variable for venv path
if [ -d "venv" ]; then
    VENV_PATH="venv"
elif [ -d ".venv" ]; then
    VENV_PATH=".venv"
elif [ -d "../venv" ]; then
    VENV_PATH="../venv"
elif [ -d "../.venv" ]; then
    VENV_PATH="../.venv"
else
    VENV_PATH="venv"
fi

DB_NAME="production.sqlite3"

# check to see if the venv folder exists
if [ ! -d "$VENV_PATH" ]; then
    echo "Virtual environment $VENV_PATH not found. Please create it before running this script."
    exit 1
fi

echo "Using virtual environment $VENV_PATH"
echo "Using database $DB_NAME"
echo ""

# load venv and run migrate
source $VENV_PATH/bin/activate
