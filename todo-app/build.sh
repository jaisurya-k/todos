#!/bin/bash
echo "Installing dependencies..."
pip install -r requirements.txt

echo "Creating templates directory..."
mkdir -p templates

echo "Build completed successfully!"