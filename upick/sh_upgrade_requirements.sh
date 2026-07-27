#!/bin/bash

# set variable for venv path
source $(dirname "$0")/env.sh

# first show the list of outdated packages
echo "Checking for outdated packages..."
# Check for outdated packages
outdated_packages=$(pip list --outdated)

# if there are no outdated packages, tell the user
if [ -z "$outdated_packages" ]; then
    echo "No outdated packages found."
else
    echo "Outdated packages found:"
    echo "$outdated_packages"

    # ask the user to confirm upgrade
    read -p "Do you want to upgrade all packages? (y/n) " -n 1 -r
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # upgrade all packages
        pip install --upgrade $(pip list --outdated | awk 'NR>2 {print $1}')
    fi
fi

# ask if we should update the requirements.txt file
read -p "Do you want to update the requirements.txt file? (y/n) " -n 1 -r
if [[ $REPLY =~ ^[Yy]$ ]]; then
    # update the requirements.txt file
    pip freeze > requirements.txt
fi

echo ""
echo "Upgrade complete."