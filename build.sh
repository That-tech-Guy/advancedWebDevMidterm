#!/usr/bin/env bash

# Stop the build if any command fails
# This prevents Render from deploying a broken version of the app
set -o errexit

# Install the packages listed in requirements.txt
pip install -r requirements.txt

# Collect static files so Django admin and browsable API styling work on Render
python manage.py collectstatic --no-input

# Apply database migrations to create the SQLite tables
python manage.py migrate

# Load the processed Kent and Essex CSV files into the SQLite database
# This makes the deployed app rebuild the 8,000-record dataset during deployment
python scripts/load_crime_data.py

# Create a demo admin user if the required environment variables are provided
# The command is allowed to fail if the user already exists, so redeploys do not break
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then
    python manage.py createsuperuser --noinput || true
fi