#!/usr/bin/env bash
# Build del back end en Render
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py cargar_datos
