#!/bin/bash
source $(dirname "$0")/env.sh

python manage.py check
