#!/bin/bash
source $(dirname "$0")/env.sh

# load venv and run migrate
source $VENV_PATH/bin/activate

# Run the check script first
$(dirname "$0")/sh_check.sh

# Capture the exit code
CHECK_STATUS=$?

# Check if the check was successful
if [ $CHECK_STATUS -ne 0 ]; then
    echo "Django check failed. Please fix the issues before resetting the database."
    exit 1
fi

# keep a max of 10 backup copies of the database, where the backup name is of the form: upickplanner.sqlite3.bak.0001, upickplanner.sqlite3.bak.0002, etc.
if [ -f "$DB_NAME" ]; then
    # find the highest number in the backup copies
    if [ -f "$DB_NAME.bak" ]; then
        # find the highest number in the backup copies
        HIGHEST_NUMBER=$(ls $DB_NAME.bak.* 2>/dev/null | sort -V | tail -n 1 | cut -d '.' -f 4 || echo "0")
        echo "Highest number: $HIGHEST_NUMBER"
        # increment the highest number
        HIGHEST_NUMBER=$((HIGHEST_NUMBER + 1))
        # rename the backup copy to the highest number
        mv $DB_NAME.bak $DB_NAME.bak.$HIGHEST_NUMBER
    fi
    cp $DB_NAME $DB_NAME.bak
fi

# reset the database
python manage.py flush --noinput

echo "Database reset complete."
