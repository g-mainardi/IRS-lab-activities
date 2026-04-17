# --- Path Configuration ---
# Modify these paths. Do not blind-copy.
$projectPath = $PSScriptRoot
$dockerPath = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
$vncViewerPath = "C:\Program Files\RealVNC\VNC Viewer\vncviewer.exe"

# Start Docker Desktop
$dockerProcess = Get-Process "Docker Desktop" -ErrorAction SilentlyContinue
if (-not $dockerProcess) {
    Write-Host "Starting Docker Desktop. Wait for the engine to initialize." -ForegroundColor Cyan
    Start-Process -FilePath $dockerPath
} else {
    Write-Host "Docker is already running. Moving on." -ForegroundColor Green
}

# Wait for Docker Engine to actually respond before trying to start the container
Write-Host "Waiting for Docker Engine to respond..." -ForegroundColor Cyan
$dockerReady = $false
while (-not $dockerReady) {
    # Suppress error output, we just want the exit code
    docker info > $null 2>&1
    if ($LASTEXITCODE -eq 0) {
        $dockerReady = $true
    } else {
        Start-Sleep -Seconds 2
    }
}

# Start the specific container and wait for internal services (VNC) to boot
Write-Host "Starting 'IRS_container'..." -ForegroundColor Cyan
docker start IRS_container
Start-Sleep -Seconds 3

# Open VS Code in the project directory
Write-Host "Opening VS Code..." -ForegroundColor Cyan
code $projectPath

# Open Windows Terminal with PowerShell and Git Bash
Write-Host "Opening terminals..." -ForegroundColor Cyan
Start-Process "wt.exe" -ArgumentList "-w 0 nt -d `"$projectPath`" -p `"PowerShell`" ; nt -d `"$projectPath`" -p `"Git Bash`""

# Open Real VNC Viewer on localhost:5900
Write-Host "Opening Real VNC Viewer..." -ForegroundColor Cyan
if (Test-Path $vncViewerPath) {
    Start-Process -FilePath $vncViewerPath -ArgumentList "localhost:5900"
} else {
    Write-Host "VNC Viewer not found at specified path. Fix the path variable." -ForegroundColor Red
}