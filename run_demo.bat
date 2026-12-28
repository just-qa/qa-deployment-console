@echo off
cd /d "%~dp0"
pip install -q pywebview
python qa_deployer_ui.py
