@echo off
cd /d "%~dp0"
del /s /q "demo_clients\client.json" >nul 2>&1
for /r demo_clients %%f in (client.json) do del "%%f" 2>nul
echo Demo clients reset to version 3.06. They are recreated on next launch.
