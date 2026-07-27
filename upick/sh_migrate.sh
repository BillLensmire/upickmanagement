#!/bin/bash
source $(dirname "$0")/env.sh

# Run the check script first
$(dirname "$0")/sh_check.sh

# Capture the exit code
CHECK_STATUS=$?

# Check if the check was successful
if [ $CHECK_STATUS -ne 0 ]; then
    echo "Django check failed. Please fix the issues before migrating."
    exit 1
fi

echo ""
echo "Migrating... production"
python manage.py migrate --settings=upick.settings_production

echo "Migrations complete."
