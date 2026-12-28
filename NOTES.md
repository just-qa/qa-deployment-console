# QA Deployment Console - Notes

**Repo:** https://github.com/just-qa/qa-deployment-console
**Sample data:** https://github.com/just-qa/qa-deployment-console/tree/main/data
**Sample clients:** https://github.com/just-qa/qa-deployment-console/tree/main/demo_clients

## Run the demo
- Quick: double-click `run_demo.bat` (needs Python; installs pywebview).
- Clickable app: run `build_exe.bat`, then open `dist\QA_Deployer\QA_Deployer.exe`.
  Keep the whole `QA_Deployer` folder together (includes `_internal`).

## Demo an upgrade
1. Open the app, pick environment (PROD / STAGED / REG PROD / REG STAGED).
2. Pick `DEMO_CLIENT_A` or `DEMO_CLIENT_B`.
3. Click **Start Deployment**.
4. Version goes 3.06.0100.01 -> 3.07.0135.197 (stored in the client's `client.json`).
5. `reset_demo.bat` sets all demo clients back to 3.06.

## Real workflow (production tool, NOT in this repo)
Paste the Service Pack + Custom installers in the deployer folder, open the
deployer, select the client, click Start. It runs `auto_apply.bat`.

## Files
| File | Purpose |
|---|---|
| `qa_deployer_ui.py` | Console UI (Python + PyWebView) |
| `demo_deploy.bat` | Fake deployment that upgrades a demo client |
| `build_exe.bat` | Builds the clickable `.exe` (PyInstaller) |
| `reset_demo.bat` | Resets demo clients to 3.06 |
| `demo_clients/` | Sample clients |
| `data/` | Sample config and log |

## Don't forget
- **Never push** the real tool, real client names, real paths/DB names, installers, `dist/` or `build/`.
- Commits link to GitHub only if git email is on the account (`git config user.email`).
- Push: `git add -A; git commit -m "msg"; git push`
