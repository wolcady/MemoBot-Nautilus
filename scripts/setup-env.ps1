$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
py -3.13 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw 'Python 3.13 venv creation failed' }
& .\.venv\Scripts\python.exe --version
if ($LASTEXITCODE -ne 0) { throw 'Environment verification failed' }
