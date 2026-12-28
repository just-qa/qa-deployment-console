# QA Deployment Console

Desktop automation console built with **Python** and **PyWebView** for running sequential service packs and custom patches with live log streaming, SQL error classification, and process-tree control.

## Key Features
- **Live Subprocess Log Streaming:** Filterable and searchable console (`ALL`, `OK`, `STEP`, `WARN`, `ERROR`).
- **Package & Result Indicators:** Real-time status pills for **Service Pack**, **Custom**, and **Overall Result** (`SUCCESS` vs. `ERROR`).
- **Smart SQL Error Filtering:** Separates real SQL failures from benign entries (`SKIPPED`, `0 failed`).
- **Safe Process Control:** Force-stops the full child process tree (`taskkill /F /T`) on abort.

## Quick Start

    pip install pywebview
    python qa_deployer_ui.py