#!/bin/sh
# Prepare the database (both commands are safe to repeat), then start the server.
set -eu
flask --app wsgi init-db
flask --app wsgi seed
exec gunicorn --bind 0.0.0.0:5000 --workers 2 --access-logfile - --no-control-socket wsgi:app
