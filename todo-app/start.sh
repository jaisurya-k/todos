#!/bin/bash
echo "Starting Todo App..."
exec gunicorn --bind 0.0.0.0:$PORT app:app --timeout 120