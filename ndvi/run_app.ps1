# PowerShell script to run the NDVI application
Write-Host "Starting NDVI Crop Health Monitoring Application..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

# Set encoding
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$env:PYTHONIOENCODING = "utf-8"

# Change to script directory
Set-Location $PSScriptRoot

# Start Flask application
Write-Host ""
Write-Host "Server starting on http://localhost:5000" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

python app.py

