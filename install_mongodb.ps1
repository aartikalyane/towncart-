# MongoDB Installation Script for Windows
# Run this script as Administrator

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "MongoDB Installation Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

# MongoDB download URL (latest stable version)
$mongoVersion = "7.0"
$downloadUrl = "https://fastdl.mongodb.org/windows/mongodb-windows-x86_64-$mongoVersion.0-signed.msi"
$installerPath = "$env:TEMP\mongodb-installer.msi"

Write-Host "Step 1: Downloading MongoDB Community Edition..." -ForegroundColor Green
Write-Host "This may take a few minutes..." -ForegroundColor Yellow

try {
    Invoke-WebRequest -Uri $downloadUrl -OutFile $installerPath -UseBasicParsing
    Write-Host "Download complete!" -ForegroundColor Green
} catch {
    Write-Host "ERROR: Failed to download MongoDB" -ForegroundColor Red
    Write-Host "Error: $_" -ForegroundColor Red
    Write-Host ""
    Write-Host "Alternative: Download manually from:" -ForegroundColor Yellow
    Write-Host "https://www.mongodb.com/try/download/community" -ForegroundColor Cyan
    exit 1
}

Write-Host ""
Write-Host "Step 2: Installing MongoDB..." -ForegroundColor Green
Write-Host "Please follow the installation wizard:" -ForegroundColor Yellow
Write-Host "  - Choose 'Complete' installation" -ForegroundColor Yellow
Write-Host "  - Check 'Install MongoDB as a Service'" -ForegroundColor Yellow
Write-Host "  - Service Name: MongoDB" -ForegroundColor Yellow
Write-Host "  - Service Account: Network Service" -ForegroundColor Yellow
Write-Host "  - Check 'Install MongoDB Compass' (optional GUI tool)" -ForegroundColor Yellow
Write-Host ""

# Run the installer
Start-Process msiexec.exe -ArgumentList "/i `"$installerPath`" /quiet /norestart" -Wait -Verb RunAs

Write-Host ""
Write-Host "Step 3: Starting MongoDB Service..." -ForegroundColor Green

# Wait a moment for service to be created
Start-Sleep -Seconds 5

# Start MongoDB service
try {
    $service = Get-Service -Name "MongoDB" -ErrorAction SilentlyContinue
    if ($service) {
        if ($service.Status -ne "Running") {
            Start-Service -Name "MongoDB"
            Write-Host "MongoDB service started!" -ForegroundColor Green
        } else {
            Write-Host "MongoDB service is already running!" -ForegroundColor Green
        }
    } else {
        Write-Host "WARNING: MongoDB service not found. Please start it manually:" -ForegroundColor Yellow
        Write-Host "  Open Services (services.msc) and start 'MongoDB' service" -ForegroundColor Yellow
    }
} catch {
    Write-Host "WARNING: Could not start MongoDB service automatically" -ForegroundColor Yellow
    Write-Host "Please start it manually from Services (services.msc)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Step 4: Verifying Installation..." -ForegroundColor Green

# Check if MongoDB is accessible
Start-Sleep -Seconds 3
try {
    $mongoPath = "C:\Program Files\MongoDB\Server\$mongoVersion.0\bin\mongo.exe"
    if (Test-Path $mongoPath) {
        Write-Host "MongoDB installed successfully!" -ForegroundColor Green
        Write-Host "Installation path: C:\Program Files\MongoDB\Server\$mongoVersion.0\" -ForegroundColor Cyan
    } else {
        Write-Host "MongoDB may be installed in a different location" -ForegroundColor Yellow
    }
} catch {
    Write-Host "Could not verify installation path" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Make sure MongoDB service is running (check Services)" -ForegroundColor White
Write-Host "2. Restart your TownCart backend server" -ForegroundColor White
Write-Host "3. Test connection: http://localhost:5000/api/health" -ForegroundColor White
Write-Host ""
Write-Host "To verify MongoDB is running:" -ForegroundColor Yellow
Write-Host "  Get-Service -Name MongoDB" -ForegroundColor Cyan
Write-Host ""

# Clean up installer
if (Test-Path $installerPath) {
    Remove-Item $installerPath -Force
}
