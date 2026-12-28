@echo off
cd /d "%~dp0"
pip install -q pyinstaller pywebview
python -m PyInstaller --noconfirm --windowed --name QA_Deployer --icon qa_logo.ico qa_deployer_ui.py
copy /y demo_deploy.bat dist\QA_Deployer\ >nul
echo Done: dist\QA_Deployer\QA_Deployer.exe
