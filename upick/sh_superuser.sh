#!/bin/bash
source $(dirname "$0")/env.sh

$(dirname "$0")/sh_check.sh

CHECK_STATUS=$?

if [ $CHECK_STATUS -ne 0 ]; then
    echo "Django check failed. Please fix the issues before creating a superuser."
    exit 1
fi

echo "Check passed. Creating superuser..."
python manage.py createsuperuser
