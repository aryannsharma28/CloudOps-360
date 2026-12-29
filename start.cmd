@echo off
cd /d "%~dp0"
docker version >nul 2>&1
if errorlevel 1 (
 echo Start Docker Desktop in Linux containers mode and retry.
 exit /b 1
)
if not exist .env (
 powershell.exe -NoProfile -Command "Set-Content -Path .env -Encoding ascii -Value ('POSTGRES_PASSWORD=' + [guid]::NewGuid().ToString('N'))"
 if errorlevel 1 exit /b 1
)
docker compose up -d --build --wait
if errorlevel 1 (
 docker compose logs --tail=25
 exit /b 1
)
docker compose ps
echo Open http://localhost:8080
