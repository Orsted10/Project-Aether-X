# Set environment variables with defaults
$env:AETHER_ASGI_HOST = if ($env:AETHER_ASGI_HOST) { $env:AETHER_ASGI_HOST } else { "0.0.0.0" }
$env:AETHER_ASGI_PORT = if ($env:AETHER_ASGI_PORT) { $env:AETHER_ASGI_PORT } else { "8080" }

# Create logs directory if it doesn't exist
$logsDir = Join-Path $PSScriptRoot "..\..\logs"
if (-not (Test-Path $logsDir)) {
    New-Item -ItemType Directory -Path $logsDir -Force | Out-Null
}

# Set log file path with timestamp
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$logFile = Join-Path $logsDir "aether-asgi-$timestamp.log"

Write-Host "Starting AETHER-X ASGI server..."
Write-Host "Host: $env:AETHER_ASGI_HOST"
Write-Host "Port: $env:AETHER_ASGI_PORT"
Write-Host "Log file: $logFile"

# Start the ASGI server with log redirection
try {
    $process = Start-Process -FilePath "python" -ArgumentList "-m", "aether_core.deploy.asgi_run" -WorkingDirectory $PSScriptRoot -RedirectStandardOutput $logFile -RedirectStandardError $logFile -PassThru
    
    Write-Host "AETHER-X ASGI server started (PID: $($process.Id))"
    Write-Host "Logs are being written to: $logFile"
    Write-Host "Press Ctrl+C to stop the server"
    
    # Wait for the process to exit or for Ctrl+C
    $process.WaitForExit()
    
} catch {
    Write-Host "Error starting ASGI server: $_"
    exit 1
}
