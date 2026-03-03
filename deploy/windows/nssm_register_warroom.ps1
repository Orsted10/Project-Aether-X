$ErrorActionPreference = "Stop"
param(
  [string]$ServiceName = "AetherWarRoom",
  [string]$PythonPath = "python",
  [string]$WorkDir = "."
)
Set-Location $WorkDir
nssm install $ServiceName $PythonPath "-c `"import asyncio; from aether_core.core_singularity import AetherCore; asyncio.run(AetherCore().start())`""
nssm set $ServiceName AppDirectory $WorkDir
nssm set $ServiceName AppExit Default Restart
New-Item -ItemType Directory -Path ".\logs" -Force | Out-Null
nssm set $ServiceName AppStdout "$WorkDir\logs\warroom-service.out.log"
nssm set $ServiceName AppStderr "$WorkDir\logs\warroom-service.err.log"
nssm start $ServiceName
