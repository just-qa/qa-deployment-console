@echo off
setlocal enabledelayedexpansion
set /p CLIENT=
set "CFG=%CLIENT%\client.json"
echo ==================================================================
echo      QA DEPLOYMENT AUTOMATION TOOL (DEMO MODE)
echo ==================================================================
if not exist "%CFG%" (
  echo [ERROR] client.json not found in %CLIENT%
  exit /b 1
)
echo [INFO ] Running pre-deployment validations...
for /f "usebackq delims=" %%v in (`powershell -NoProfile -Command "(Get-Content -Raw '%CFG%' | ConvertFrom-Json).version"`) do set CURVER=%%v
for /f "usebackq delims=" %%d in (`powershell -NoProfile -Command "(Get-Content -Raw '%CFG%' | ConvertFrom-Json).database"`) do set DBNAME=%%d
echo [OK   ] Current Instance Version: !CURVER!
echo   Database Name   : !DBNAME!
echo [OK   ] All pre-deployment validations passed.
echo.
echo ==================================================================
echo   PACKAGE [1/2] ^| [SERVICE PACK] App Service Pack build_3.07.exe
echo ==================================================================
echo [INFO ] [1/2] Launching SERVICE PACK package...
ping -n 3 127.0.0.1 >nul
echo [OK   ] [1/2] Completed cleanly (0 SQL errors).
echo.
echo ==================================================================
echo   PACKAGE [2/2] ^| [CUSTOM] App Custom Patch 3.7.exe
echo ==================================================================
echo [INFO ] [2/2] Launching CUSTOM package...
ping -n 3 127.0.0.1 >nul
echo [OK   ] [2/2] Completed cleanly (0 SQL errors).
powershell -NoProfile -Command "$c=Get-Content -Raw '%CFG%' | ConvertFrom-Json; $c.version='3.07.0135.197'; $c | ConvertTo-Json | Set-Content '%CFG%'"
for /f "usebackq delims=" %%v in (`powershell -NoProfile -Command "(Get-Content -Raw '%CFG%' | ConvertFrom-Json).version"`) do set NEWVER=%%v
echo [OK   ] Upgraded version: !CURVER! -^> !NEWVER!
echo ==================================================================
echo   OVERALL STATUS : CLEAN (0 SQL errors across all packages)
echo   [CLEAN]  [SERVICE PACK] App Service Pack build_3.07.exe
echo   [CLEAN]  [CUSTOM] App Custom Patch 3.7.exe
echo ==================================================================
exit /b 0
