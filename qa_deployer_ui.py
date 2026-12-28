import os
import sys
import json
import threading
import subprocess
from datetime import datetime
import webview
import tempfile
os.environ['WEBVIEW2_USER_DATA_FOLDER'] = os.path.join(tempfile.gettempdir(), 'QA_Deployer_WV2')
os.environ['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'] = '--disable-gpu'

BASE_DIR = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
DEFAULT_BAT = os.path.join(BASE_DIR, 'demo_deploy.bat')
ENVS = {
    'PROD': os.path.join(BASE_DIR, 'demo_clients', 'PROD'),
    'STAGED': os.path.join(BASE_DIR, 'demo_clients', 'STAGED'),
    'REG_PROD': os.path.join(BASE_DIR, 'demo_clients', 'REGRESSION', 'PROD'),
    'REG_STAGED': os.path.join(BASE_DIR, 'demo_clients', 'REGRESSION', 'STAGED'),
}

HTML_UI = r'''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>QA DEPLOYMENT CONSOLE</title>
<style>
  :root {
    --bg: #050811;
    --card: rgba(15, 23, 42, 0.72);
    --border: rgba(148, 163, 184, 0.16);
    --text: #f8fafc;
    --muted: #94a3b8;
    --blue: #3b82f6;
    --cyan: #38bdf8;
    --green: #22c55e;
    --amber: #f59e0b;
    --red: #ef4444;
    --purple: #a78bfa;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', system-ui, sans-serif; }
  body {
    background-color: var(--bg);
    background-image:
      radial-gradient(circle at 15% 15%, rgba(56, 189, 248, 0.12), transparent 38%),
      radial-gradient(circle at 85% 20%, rgba(99, 102, 241, 0.14), transparent 42%),
      radial-gradient(circle at 50% 95%, rgba(34, 197, 94, 0.08), transparent 40%),
      linear-gradient(rgba(148, 163, 184, 0.035) 1px, transparent 1px),
      linear-gradient(90deg, rgba(148, 163, 184, 0.035) 1px, transparent 1px);
    background: linear-gradient(160deg, #0b1120 0%, #050811 100%);
    color: var(--text);
    height: 100vh;
    display: flex;
    flex-direction: column;
    padding: 14px;
    gap: 10px;
    overflow: hidden;
  }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
  }
  /* Header */
  .header {
    display: flex; justify-content: space-between; align-items: center;
    padding: 12px 18px;
  }
  .brand { display: flex; align-items: center; gap: 12px; }
  .logo {
    width: 38px; height: 38px; border-radius: 10px;
    background: linear-gradient(135deg, #2563eb, #38bdf8);
    display: flex; align-items: center; justify-content: center;
    font-weight: 900; font-size: 15px; letter-spacing: 0.5px;
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.35);
  }
  .brand h1 { font-size: 17px; letter-spacing: 0.4px; }
  .brand p { font-size: 11px; color: var(--muted); }
  .hdr-right { display: flex; align-items: center; gap: 12px; }
  .clock { font-family: Consolas, monospace; font-size: 12px; color: #cbd5e1; }
  .badge {
    padding: 6px 14px; border-radius: 999px; font-size: 11px; font-weight: 700;
    letter-spacing: 0.6px; display: inline-flex; align-items: center; gap: 7px;
    background: rgba(34, 197, 94, 0.14); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.35);
  }
  .badge.running { background: rgba(245, 158, 11, 0.16); color: #fbbf24; border-color: rgba(245, 158, 11, 0.4); }
  .badge.error { background: rgba(239, 68, 68, 0.16); color: #f87171; border-color: rgba(239, 68, 68, 0.4); }
  .dot { width: 8px; height: 8px; border-radius: 50%; background: currentColor;  }
  .running .dot { animation: pulse 0.8s infinite; }
  @keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.35; transform: scale(0.85); } }

  /* Controls */
  .controls-card { padding: 12px 16px; }
  .controls { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
  .seg { display: flex; background: rgba(2, 6, 23, 0.85); border: 1px solid var(--border); border-radius: 8px; padding: 3px; }
  .seg button {
    background: transparent; color: var(--muted); border: none; padding: 6px 12px;
    border-radius: 6px; font-size: 11px; font-weight: 600; cursor: pointer; transition: 0.2s;
  }
  .seg button.active { background: var(--blue); color: white; box-shadow: 0 0 10px rgba(59,130,246,0.35); }
  select, input[type="text"] {
    background: rgba(2, 6, 23, 0.85); color: var(--text); border: 1px solid var(--border);
    border-radius: 8px; padding: 8px 12px; font-size: 13px; outline: none;
  }
  select { flex: 1; min-width: 190px; }
  .btn {
    background: rgba(30, 41, 59, 0.9); color: var(--text); border: 1px solid var(--border);
    border-radius: 8px; padding: 8px 13px; font-size: 12px; font-weight: 600;
    cursor: pointer; transition: 0.2s;
  }
  .btn:hover:not(:disabled) { background: #334155; transform: translateY(-1px); }
  .btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .btn-primary {
    background: linear-gradient(135deg, #2563eb, #0284c7); border: none;
    box-shadow: 0 0 14px rgba(56, 189, 248, 0.25);
  }
  .btn-primary:hover:not(:disabled) {
    background: linear-gradient(135deg, #3b82f6, #0ea5e9);
    box-shadow: 0 0 22px rgba(56, 189, 248, 0.5);
  }
  .btn-danger { background: rgba(220, 38, 38, 0.85); border: none; }
  .btn-danger:hover:not(:disabled) { background: #dc2626; }
  .path-preview { font-family: Consolas, monospace; font-size: 11px; color: #64748b; margin-top: 6px; }

  /* Stepper */
  .stepper { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; }
  .step {
    background: rgba(15, 23, 42, 0.72); border: 1px solid var(--border); border-radius: 8px;
    padding: 8px 10px; font-size: 11px; color: var(--muted); transition: 0.3s;
    display: flex; align-items: center; gap: 7px;
  }
  .step .num {
    width: 19px; height: 19px; border-radius: 50%; background: #1e293b;
    display: inline-flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 700;
  }
  .step.active { border-color: var(--cyan); color: #e0f2fe; background: rgba(56, 189, 248, 0.14); box-shadow: 0 0 14px rgba(56, 189, 248, 0.18); }
  .step.active .num { background: var(--cyan); color: #082f49; }
  .step.done { border-color: rgba(34, 197, 94, 0.65); color: #ecfdf5; background: linear-gradient(135deg, rgba(16, 185, 129, 0.22), rgba(34, 197, 94, 0.12)); box-shadow: 0 0 12px rgba(34, 197, 94, 0.22); }
  .step.done .num { background: var(--green); color: #052e16; }

  /* Main Split Layout */
  .main-grid { flex: 1; display: grid; grid-template-columns: 290px 1fr; gap: 10px; min-height: 0; }
  .sidebar { display: flex; flex-direction: column; gap: 10px; min-height: 0; }
  .side-card { padding: 12px 14px; display: flex; flex-direction: column; gap: 8px; }
  .side-title { font-size: 10px; font-weight: 700; letter-spacing: 0.7px; color: #64748b; text-transform: uppercase; }
  .pkg-list { display: flex; flex-direction: column; gap: 6px; max-height: 150px; overflow-y: auto; }
  .pkg-item {
    background: rgba(2, 6, 23, 0.75); border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 8px; padding: 8px 10px; font-size: 11px;
  }
  .pkg-name { color: #e0f2fe; font-weight: 600; word-break: break-all; }
  .pkg-meta { color: #64748b; font-size: 10px; margin-top: 2px; font-family: Consolas, monospace; }
  .stat-row { display: flex; justify-content: space-between; font-size: 12px; padding: 4px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.08); }
  .stat-row:last-child { border-bottom: none; }
  .stat-val { font-family: Consolas, monospace; font-weight: 700; }

  /* Right Console Panel */
  .right-col { display: flex; flex-direction: column; gap: 10px; min-height: 0; }
  .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  .kpi { padding: 10px 14px; }
  .kpi label { font-size: 10px; text-transform: uppercase; letter-spacing: 0.6px; color: #64748b; font-weight: 700; }
  .kpi .val { font-family: Consolas, monospace; font-size: 15px; font-weight: 700; margin-top: 3px; }

  .console-wrap { flex: 1; display: flex; flex-direction: column; min-height: 0; overflow: hidden; }
  .console-bar {
    display: flex; justify-content: space-between; align-items: center; gap: 10px;
    padding: 8px 12px; background: rgba(2, 6, 23, 0.7); border-bottom: 1px solid var(--border);
  }
  .filters button { padding: 4px 10px; font-size: 11px; }
  .log-box {
    flex: 1; background: rgba(2, 6, 23, 0.9); padding: 12px 14px; overflow-y: auto;
    font-family: Consolas, 'Cascadia Code', monospace; font-size: 12px; line-height: 1.5;
  }
  .line { white-space: pre-wrap; word-break: break-word; }
  .INFO { color: #cbd5e1; }
  .OK { color: #4ade80; }
  .STEP { color: #38bdf8; }
  .WARN { color: #fcd34d; }
  .ERROR { color: #fb7185; }
  .HEADER { color: #818cf8; }
  .OK { color: #4ade80; }
  .pkg-strip { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 10px; }
  .pkg-pill { padding: 10px 14px; border-radius: 10px; border: 1px solid rgba(148,163,184,0.22); background: rgba(15,23,42,0.72); display: flex; justify-content: space-between; align-items: center; }
  .pkg-pill .lbl { font-size: 11px; font-weight: 700; letter-spacing: 0.08em; color: #94a3b8; }
  .pkg-pill .st { font-size: 12px; font-weight: 800; letter-spacing: 0.04em; color: #cbd5e1; }
  .pkg-pill.sp-run { border-color: rgba(56,189,248,0.65); background: rgba(14,165,233,0.14); }
  .pkg-pill.sp-run .st { color: #38bdf8; }
  .pkg-pill.cu-run { border-color: rgba(192,132,252,0.65); background: rgba(168,85,247,0.14); }
  .pkg-pill.cu-run .st { color: #c084fc; }
  .pkg-pill.st-ok { border-color: rgba(34,197,94,0.75); background: rgba(22,163,74,0.18); }
  .pkg-pill.st-ok .st { color: #4ade80; }
  .pkg-pill.st-err { border-color: rgba(248,113,113,0.8); background: rgba(220,38,38,0.2); }
  .pkg-pill.st-err .st { color: #f87171; }
  .line.pkg-sp { margin-top: 8px; padding: 4px 8px; border-left: 3px solid #38bdf8; background: rgba(14,165,233,0.14); color: #7dd3fc; font-weight: 700; }
  .line.pkg-custom { margin-top: 8px; padding: 4px 8px; border-left: 3px solid #c084fc; background: rgba(168,85,247,0.14); color: #d8b4fe; font-weight: 700; }
  .line.res-ok { margin-top: 4px; padding: 5px 8px; border-left: 3px solid #22c55e; background: rgba(22,163,74,0.18); color: #86efac; font-weight: 700; }
  .line.res-err { margin-top: 4px; padding: 5px 8px; border-left: 3px solid #ef4444; background: rgba(220,38,38,0.22); color: #fca5a5; font-weight: 700; }
</style>
</head>
<body>
  <div class="card header">
    <div class="brand">
      <div class="logo">APP</div>
      <div>
        <h1>QA DEPLOYMENT CONSOLE</h1>
        <p>Automated Service Pack & Database Migration • QA Command Center</p>
      </div>
    </div>
    <div class="hdr-right">
      <div class="clock" id="liveClock">--:--:--</div>
      <div id="statusBadge" class="badge"><span class="dot"></span><span id="statusText">SYSTEM READY</span></div>
    </div>
  </div>

  <div class="card controls-card">
    <div class="controls">
      <div class="seg" id="envSeg">
        <button class="active" onclick="setEnv('PROD', this)">PROD</button>
        <button onclick="setEnv('STAGED', this)">STAGED</button>
        <button onclick="setEnv('REG_PROD', this)">REG PROD</button>
        <button onclick="setEnv('REG_STAGED', this)">REG STAGED</button>
      </div>
      <select id="clientSelect" onchange="onClientChange()"></select>
      <button class="btn" onclick="refreshAll()">↻ Refresh</button>
      <button class="btn" onclick="browseFolder()">Browse...</button>
      <button class="btn btn-primary" id="runBtn" onclick="startDeploy()">▶ Start Deployment</button>
      <button class="btn btn-danger" id="stopBtn" onclick="stopDeploy()" disabled>■ Stop</button>
    </div>
    <div class="path-preview" id="pathPreview">Target Path: -</div>
  </div>

  <div class="stepper">
    <div class="step" id="st1"><span class="num">1</span>Env Check</div>
    <div class="step" id="st2"><span class="num">2</span>DB Connection</div>
    <div class="step" id="st3"><span class="num">3</span>Installer Queue</div>
    <div class="step" id="st4"><span class="num">4</span>SQL & Files</div>
    <div class="step" id="st5"><span class="num">5</span>Audit Log</div>
  </div>

  <div class="main-grid">
    <!-- Left Sidebar -->
    <div class="sidebar">
      <div class="card side-card">
        <div class="side-title">Detected Packages (Queue)</div>
        <div class="pkg-list" id="pkgList">
          <div class="pkg-item"><div class="pkg-name">Scanning folder...</div></div>
        </div>
      </div>

      <div class="card side-card">
        <div class="side-title">Environment Overview</div>
        <div class="stat-row"><span>PROD Clients</span><span class="stat-val" id="statProd" style="color:#38bdf8">—</span></div>
        <div class="stat-row"><span>STAGED Clients</span><span class="stat-val" id="statStaged" style="color:#a78bfa">—</span></div>
        <div class="stat-row"><span>demo_deploy.bat</span><span class="stat-val" id="statBat" style="color:#4ade80">—</span></div>
        <div class="stat-row"><span>Ready Installers</span><span class="stat-val" id="statPkgs" style="color:#fbbf24">0</span></div>
      </div>

      <div class="card side-card" style="flex:1;">
        <div class="side-title">QA READINESS CHECK</div>
        <div class="stat-row"><span>Target Selected</span><span class="stat-val" id="chkClient" style="color:#4ade80">YES</span></div>
        <div class="stat-row"><span>Script Linked</span><span class="stat-val" id="chkBat" style="color:#4ade80">YES</span></div>
        <div class="stat-row"><span>Hidden CMD Mode</span><span class="stat-val" style="color:#4ade80">ACTIVE</span></div>
        <div class="stat-row"><span>Auto-Enter Pause</span><span class="stat-val" style="color:#4ade80">ACTIVE</span></div>
      </div>
    </div>

    <!-- Right Console Area -->
    <div class="right-col">
      <div class="kpis">
        <div class="card kpi"><label>Current Version</label><div class="val" id="kpiVer" style="color:#38bdf8">—</div></div>
        <div class="card kpi"><label>Target Database</label><div class="val" id="kpiDb" style="color:#a78bfa">—</div></div>
        <div class="card kpi"><label>SQL Warnings / Errors</label><div class="val" id="kpiSql" style="color:#4ade80">0 W • 0 E</div></div>
        <div class="card kpi"><label>Elapsed Time</label><div class="val" id="kpiTime">00:00</div></div>
      </div>
      <div class="pkg-strip">
        <div class="pkg-pill" id="pillSp"><span class="lbl">SERVICE PACK</span><span class="st" id="valSp">WAITING</span></div>
        <div class="pkg-pill" id="pillCustom"><span class="lbl">CUSTOM</span><span class="st" id="valCustom">WAITING</span></div>
        <div class="pkg-pill" id="pillOverall"><span class="lbl">OVERALL RESULT</span><span class="st" id="valOverall">READY</span></div>
      </div>

      <div class="card console-wrap">
        <div class="console-bar">
          <div class="seg filters" id="filterSeg">
            <button class="active" onclick="setFilter('ALL', this)">ALL</button>
            <button onclick="setFilter('OK', this)">OK</button>
            <button onclick="setFilter('STEP', this)">STEP</button>
            <button onclick="setFilter('WARN', this)">WARN</button>
            <button onclick="setFilter('ERROR', this)">ERROR</button>
          </div>
          <div style="display:flex; gap:8px; align-items:center;">
            <input type="text" id="searchInput" placeholder="Search logs..." oninput="renderLogs()" style="padding:4px 10px; font-size:11px; width:170px;">
            <button class="btn" style="padding:4px 10px; font-size:11px;" onclick="exportLog()">Export</button>
            <button class="btn" style="padding:4px 10px; font-size:11px;" onclick="clearLogs()">Clear</button>
          </div>
        </div>
        <div class="log-box" id="logBox"></div>
      </div>
    </div>
  </div>

<script>
  let currentEnv = 'PROD', selectedPath = '', allLogs = [], activeFilter = 'ALL';
  let warnCount = 0, errCount = 0, timerId = null, startTime = 0;

  setInterval(() => {
    document.getElementById('liveClock').textContent = new Date().toLocaleTimeString();
  }, 1000);

  async function waitApi() {
    while (!window.pywebview || !window.pywebview.api) await new Promise(r => setTimeout(r, 80));
    await refreshAll();
    window.onLogLine('[INFO] QA Deployment Command Center initialized.');
    window.onLogLine('[OK] Hidden console bridge & auto-pause handler ready.');
    window.onLogLine('------------------------------------------------------------');
    window.onLogLine('[INFO] Ready to deploy. Pumili ng client sa itaas at i-click ang Start Deployment.');
    window.onLogLine('[INFO] Lahat ng SQL errors at deployment logs ay lalabas dito.');
    window.onLogLine('------------------------------------------------------------');
  }
  window.addEventListener('load', () => { setTimeout(waitApi, 1000); });

  async function refreshAll() { if (!document.getElementById('runBtn').disabled) resetUI();
    const info = await window.pywebview.api.get_overview();
    document.getElementById('statProd').textContent = info.prod_count;
    document.getElementById('statStaged').textContent = info.staged_count;
    document.getElementById('statBat').textContent = info.bat_exists ? 'LINKED' : 'MISSING';
    document.getElementById('statBat').style.color = info.bat_exists ? '#4ade80' : '#f87171';
    document.getElementById('chkBat').textContent = info.bat_exists ? 'YES' : 'NO';
    document.getElementById('chkBat').style.color = info.bat_exists ? '#4ade80' : '#f87171';
    document.getElementById('statPkgs').textContent = info.packages.length;

    const list = document.getElementById('pkgList');
    list.innerHTML = '';
    if (!info.packages.length) {
      list.innerHTML = '<div class="pkg-item"><div class="pkg-name" style="color:#94a3b8;">No .exe service pack found</div></div>';
    } else {
      info.packages.forEach(p => {
        const div = document.createElement('div');
        div.className = 'pkg-item';
        div.innerHTML = `<div class="pkg-name">${p.name}</div><div class="pkg-meta">${p.size_mb} MB • READY</div>`;
        list.appendChild(div);
      });
    }
    await loadClients();
  }

  async function setEnv(env, btn) {
    currentEnv = env;
    document.querySelectorAll('#envSeg button').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    await loadClients();
  }

  async function loadClients() {
    const res = await window.pywebview.api.get_clients(currentEnv);
    const sel = document.getElementById('clientSelect');
    sel.innerHTML = '';
    if (!res.clients.length) {
      sel.innerHTML = '<option value="">No folders found</option>';
      selectedPath = '';
      document.getElementById('pathPreview').textContent = 'Target Path: ' + res.base + ' (not found)';
      document.getElementById('chkClient').textContent = 'NO';
      document.getElementById('chkClient').style.color = '#f87171';
      return;
    }
    res.clients.forEach(c => {
      const opt = document.createElement('option');
      opt.value = res.base + '\\' + c; opt.textContent = c;
      sel.appendChild(opt);
    });
    onClientChange();
  }

  function onClientChange() {
    const sel = document.getElementById('clientSelect');
    selectedPath = sel.value;
    const name = sel.options[sel.selectedIndex]?.text || '—';
    document.getElementById('pathPreview').textContent = 'Target Path: ' + (selectedPath || '-');
    document.getElementById('kpiDb').textContent = name.toLowerCase();
    document.getElementById('chkClient').textContent = selectedPath ? 'YES' : 'NO';
    document.getElementById('chkClient').style.color = selectedPath ? '#4ade80' : '#f87171';
  }

  async function browseFolder() {
    const folder = await window.pywebview.api.browse_folder();
    if (folder) {
      selectedPath = folder;
      const name = folder.split('\\').pop();
      const sel = document.getElementById('clientSelect');
      const opt = document.createElement('option');
      opt.value = folder; opt.textContent = name; opt.selected = true;
      sel.appendChild(opt);
      document.getElementById('pathPreview').textContent = 'Target Path: ' + folder;
      document.getElementById('kpiDb').textContent = name.toLowerCase();
    }
  }

  function openFolder() { if (selectedPath) window.pywebview.api.open_folder(selectedPath); }

  function setStatus(state, text) {
    const b = document.getElementById('statusBadge');
    b.className = 'badge' + (state === 'running' ? ' running' : state === 'error' ? ' error' : '');
    document.getElementById('statusText').textContent = text;
  }

  function setStep(num) {
    for (let i = 1; i <= 5; i++) {
      const el = document.getElementById('st' + i);
      const badge = el.querySelector('.num');
      el.classList.remove('active', 'done');
      if (i < num) {
        el.classList.add('done');
        if (badge) badge.textContent = '✓';
      } else {
        if (badge) badge.textContent = String(i);
        if (i === num) el.classList.add('active');
      }
    }
  }

  function resetSteps() { for (let i = 1; i <= 5; i++) document.getElementById('st' + i).classList.remove('active', 'done'); }

  function startTimer() {
    startTime = Date.now(); clearInterval(timerId);
    timerId = setInterval(() => {
      const s = Math.floor((Date.now() - startTime) / 1000);
      document.getElementById('kpiTime').textContent = `${String(Math.floor(s/60)).padStart(2,'0')}:${String(s%60).padStart(2,'0')}`;
    }, 500);
  }

  let activePkgType = null, hasSummaryError = false;

  function setPill(which, cls, label) {
    const map = { sp: ['pillSp', 'valSp'], custom: ['pillCustom', 'valCustom'], overall: ['pillOverall', 'valOverall'] };
    const pair = map[which]; if (!pair) return;
    const pill = document.getElementById(pair[0]), val = document.getElementById(pair[1]);
    if (pill) pill.className = 'pkg-pill' + (cls ? ' ' + cls : '');
    if (val) val.textContent = label;
  }

  async function startDeploy() {
    if (!selectedPath) return alert('Pumili muna ng client folder.');
    warnCount = 0; errCount = 0; activePkgType = null; hasSummaryError = false;
    document.getElementById('kpiVer').textContent = '\u2014';
    setPill('sp', '', 'WAITING');
    setPill('custom', '', 'WAITING');
    setPill('overall', 'sp-run', 'DEPLOYING...');
    updateSqlKpi(); resetSteps(); setStep(1); setStatus('running', 'DEPLOYING...');
    document.getElementById('runBtn').disabled = true;
    document.getElementById('stopBtn').disabled = false;
    startTimer();
    window.onLogLine(`[INFO] Starting deployment for: ${selectedPath}`);
    await window.pywebview.api.start_deploy(selectedPath);
  }

  async function stopDeploy() { await window.pywebview.api.stop_deploy(); }

  function classify(text) {
    const u = text.toUpperCase();
    if (u.includes('OVERALL STATUS')) return u.includes('CLEAN') ? 'OK' : 'ERROR';
    if (u.includes('[CLEAN]')) return 'OK';
    if (u.includes('SKIPPED') || u.includes('UNCHANGED') || /\b0\s+FAILED\b/.test(u) || u.includes('0 SQL ERROR')) {
      return /\[OK\s*\]/.test(u) ? 'OK' : 'INFO';
    }
    if (/\[ERROR\s*\]/.test(u) || u.includes('SQL ERROR(S)') || (u.includes('FAILED') && !/\b0\s+FAILED\b/.test(u))) return 'ERROR';
    if (/\[WARN\s*\]/.test(u) || u.includes('WARNING')) return 'WARN';
    if (/\[OK\s*\]/.test(u)) return 'OK';
    if (/\[STEP\s*\]/.test(u)) return 'STEP';
    if (text.startsWith('===') || text.startsWith('---') || u.includes('PACKAGE [')) return 'HEADER';
    return 'INFO';
  }

  function extraLineClass(text) {
    const u = text.toUpperCase();
    if (u.includes('OVERALL STATUS')) return u.includes('CLEAN') ? ' res-ok' : ' res-err';
    if ((u.includes('PACKAGE [') && u.includes('SERVICE PACK')) || u.includes('LAUNCHING SERVICE PACK')) return ' pkg-sp';
    if ((u.includes('PACKAGE [') && u.includes('CUSTOM')) || u.includes('LAUNCHING CUSTOM')) return ' pkg-custom';
    if (u.includes('[CLEAN]') && (u.includes('[SERVICE PACK]') || u.includes('[CUSTOM]'))) return ' res-ok';
    if (u.includes('[ERROR]') && (u.includes('[SERVICE PACK]') || u.includes('[CUSTOM]'))) return ' res-err';
    return '';
  }

  function updateSqlKpi() {
    const el = document.getElementById('kpiSql');
    el.textContent = `${warnCount} W \u2022 ${errCount} E`;
    el.style.color = errCount > 0 ? '#f87171' : warnCount > 0 ? '#fbbf24' : '#4ade80';
  }

  function finalizeUnusedPills() {
    if (document.getElementById('valSp')?.textContent === 'WAITING') setPill('sp', '', 'NOT IN QUEUE');
    if (document.getElementById('valCustom')?.textContent === 'WAITING') setPill('custom', '', 'NOT IN QUEUE');
  }

  window.onLogLine = function(text) {
    const tag = classify(text);
    allLogs.push({ text, tag });
    if (text.includes('Current Version') || text.includes('Current Instance Version')) {
      const m = text.match(/(\d+\.\d+\.\d+\.\d+)/);
      if (m) document.getElementById('kpiVer').textContent = m[1];
    }
    if (text.includes('Database Name') && text.includes(':')) {
      const db = text.split(':')[1].trim();
      if (db) document.getElementById('kpiDb').textContent = db;
    }
    if (tag === 'WARN') { warnCount++; updateSqlKpi(); }
    if (tag === 'ERROR') { errCount++; updateSqlKpi(); }
    const u = text.toUpperCase();
    if (u.includes('LAUNCHING SERVICE PACK') || (u.includes('PACKAGE [') && u.includes('[SERVICE PACK]'))) {
      activePkgType = 'sp'; setPill('sp', 'sp-run', 'INSTALLING...');
    } else if (u.includes('LAUNCHING CUSTOM') || (u.includes('PACKAGE [') && u.includes('[CUSTOM]'))) {
      activePkgType = 'custom'; setPill('custom', 'cu-run', 'INSTALLING...');
    }
    if (u.includes('COMPLETED CLEANLY')) {
      if (activePkgType === 'sp') setPill('sp', 'st-ok', '\u2713 SUCCESS');
      else if (activePkgType === 'custom') setPill('custom', 'st-ok', '\u2713 SUCCESS');
    } else if (u.includes('COMPLETED WITH') && u.includes('SQL ERROR')) {
      hasSummaryError = true;
      if (activePkgType === 'sp') setPill('sp', 'st-err', '\u2715 SQL ERROR');
      else if (activePkgType === 'custom') setPill('custom', 'st-err', '\u2715 SQL ERROR');
    }
    if (u.includes('[CLEAN]') && u.includes('[SERVICE PACK]')) setPill('sp', 'st-ok', '\u2713 SUCCESS (CLEAN)');
    if (u.includes('[ERROR]') && u.includes('[SERVICE PACK]')) { hasSummaryError = true; setPill('sp', 'st-err', '\u2715 ERROR'); }
    if (u.includes('[CLEAN]') && u.includes('[CUSTOM]')) setPill('custom', 'st-ok', '\u2713 SUCCESS (CLEAN)');
    if (u.includes('[ERROR]') && u.includes('[CUSTOM]')) { hasSummaryError = true; setPill('custom', 'st-err', '\u2715 ERROR'); }

    if (u.includes('PRE-DEPLOYMENT') || u.includes('LOADING CONFIGURATION')) setStep(1);
    else if (u.includes('CONNECTION TEST') || u.includes('MYSQL CONNECTION')) setStep(2);
    else if (u.includes('DEPLOYMENT QUEUE') || u.includes('LAUNCHING SERVICE PACK') || u.includes('LAUNCHING CUSTOM')) setStep(3);
    else if (u.includes('APPLYING FILES') || u.includes('PROCEEDING TO INSTALLATION')) setStep(4);
    else if (u.includes('CHECKING MYSQL.LOG') || u.includes('SUMMARY')) setStep(5);
    if (u.includes('OVERALL STATUS')) {
      clearInterval(timerId); setStep(6); finalizeUnusedPills();
      document.getElementById('runBtn').disabled = false;
      document.getElementById('stopBtn').disabled = true;
      if (u.includes('CLEAN') && !u.includes('ATTENTION')) {
        setStatus('ok', 'ALL SUCCESS'); setPill('overall', 'st-ok', '\u2713 ALL SUCCESS');
      } else {
        hasSummaryError = true;
        setStatus('error', 'WITH SQL ERRORS'); setPill('overall', 'st-err', '\u2715 WITH ERRORS');
      }
    }
    const search = document.getElementById('searchInput').value.toLowerCase();
    if ((activeFilter === 'ALL' || activeFilter === tag) && (!search || text.toLowerCase().includes(search))) {
      const box = document.getElementById('logBox');
      const div = document.createElement('div');
      div.className = 'line ' + tag + extraLineClass(text); div.textContent = text;
      box.appendChild(div); box.scrollTop = box.scrollHeight;
    }
  };

  window.onDeployDone = function(code) {
    clearInterval(timerId); finalizeUnusedPills();
    document.getElementById('runBtn').disabled = false;
    document.getElementById('stopBtn').disabled = true;
    if (code !== 0) {
      setStatus('error', 'FAILED / STOPPED'); setPill('overall', 'st-err', '\u2715 FAILED / STOPPED');
    } else if (hasSummaryError || errCount > 0) {
      setStep(6); setStatus('error', 'WITH SQL ERRORS'); setPill('overall', 'st-err', '\u2715 WITH ERRORS');
    } else {
      setStep(6); setStatus('ok', 'ALL SUCCESS'); setPill('overall', 'st-ok', '\u2713 ALL SUCCESS');
    }
  };
  function setFilter(f, btn) {
    activeFilter = f;
    document.querySelectorAll('#filterSeg button').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    renderLogs();
  }

  function renderLogs() {
    const box = document.getElementById('logBox');
    const search = document.getElementById('searchInput').value.toLowerCase();
    box.innerHTML = '';
    allLogs.forEach(item => {
      if ((activeFilter === 'ALL' || activeFilter === item.tag) && (!search || item.text.toLowerCase().includes(search))) {
        const div = document.createElement('div');
        div.className = 'line ' + item.tag; div.textContent = item.text;
        box.appendChild(div);
      }
    });
    box.scrollTop = box.scrollHeight;
  }

  function resetUI() {
    allLogs = [];
    warnCount = 0;
    errCount = 0;
    clearInterval(timerId);
    document.getElementById('kpiVer').textContent = '—';
    document.getElementById('kpiTime').textContent = '00:00';
    updateSqlKpi();
    resetSteps();
    setStatus('ok', 'SYSTEM READY');
    document.getElementById('logBox').innerHTML = '';
    document.getElementById('runBtn').disabled = false;
    document.getElementById('stopBtn').disabled = true;
  }

  function clearLogs() {
    resetUI();
    window.onLogLine('[INFO] Console cleared. Ready for next deployment.');
  }

  async function exportLog() {
    if (!allLogs.length) return alert('Walang logs na mai-export.');
    const msg = await window.pywebview.api.export_log(allLogs.map(l => l.text).join('\n'));
    if (msg) alert(msg);
  }
</script>
</body>
</html>
'''

class Api:
    def __init__(self):
        self.process = None
        self._window = None

    def get_overview(self):
        prod_count = len([f for f in os.listdir(ENVS['PROD']) if os.path.isdir(os.path.join(ENVS['PROD'], f))]) if os.path.isdir(ENVS['PROD']) else 0
        staged_count = len([f for f in os.listdir(ENVS['STAGED']) if os.path.isdir(os.path.join(ENVS['STAGED'], f))]) if os.path.isdir(ENVS['STAGED']) else 0
        packages = []
        if os.path.isdir(BASE_DIR):
            for f in sorted(os.listdir(BASE_DIR)):
                if f.lower().endswith('.exe') and 'deployer' not in f.lower():
                    size_mb = round(os.path.getsize(os.path.join(BASE_DIR, f)) / (1024 * 1024), 1)
                    packages.append({'name': f, 'size_mb': size_mb})
        return {
            'prod_count': prod_count,
            'staged_count': staged_count,
            'bat_exists': os.path.isfile(DEFAULT_BAT),
            'packages': packages
        }

    def get_clients(self, env='PROD'):
        base = ENVS.get(env, ENVS['PROD'])
        if not os.path.isdir(base):
            return {'base': base, 'clients': []}
        return {'base': base, 'clients': sorted([f for f in os.listdir(base) if os.path.isdir(os.path.join(base, f))])}

    def browse_folder(self):
        res = self._window.create_file_dialog(webview.FOLDER_DIALOG)
        return os.path.normpath(res[0]) if res else ''

    def open_folder(self, path):
        if os.path.isdir(path): os.startfile(path)

    def export_log(self, content):
        stamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        res = self._window.create_file_dialog(webview.SAVE_DIALOG, save_filename=f'deploy_log_{stamp}.txt', file_types=('Text Files (*.txt)',))
        if res:
            p = res if isinstance(res, str) else res[0]
            with open(p, 'w', encoding='utf-8') as f: f.write(content)
            return f'Saved: {p}'
        return ''

    def start_deploy(self, client_path):
        threading.Thread(target=self._run, args=(client_path,), daemon=True).start()

    def _emit(self, line):
        if self._window:
            self._window.evaluate_js(f'window.onLogLine({json.dumps(line)})')

    def _run(self, client_path):
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            self.process = subprocess.Popen(
                ['cmd.exe', '/c', DEFAULT_BAT],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, cwd=BASE_DIR,
                startupinfo=startupinfo, creationflags=subprocess.CREATE_NO_WINDOW, env={**os.environ, '__COMPAT_LAYER': 'RunAsInvoker'}
            )
            if self.process.stdin:
                self.process.stdin.write(client_path + '\r\n\r\n')
                self.process.stdin.flush()
            last_line = ''
            for line in self.process.stdout:
                cleaned = line.rstrip()
                if cleaned and cleaned != last_line:
                    self._emit(cleaned)
                    last_line = cleaned
            self.process.wait()
            code = self.process.returncode
            self._emit('[OK] Deployment finished successfully.' if code == 0 else f'[ERROR] Process exited with code {code}.')
            self._window.evaluate_js(f'window.onDeployDone({code})')
        except Exception as e:
            self._emit(f'[ERROR] {str(e)}')
            self._window.evaluate_js('window.onDeployDone(-1)')

    def stop_deploy(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self._emit('[INFO] Deployment stopped by user.')

def ensure_demo():
    for env in ENVS.values():
        for name in ('DEMO_CLIENT_A', 'DEMO_CLIENT_B'):
            d = os.path.join(env, name)
            os.makedirs(d, exist_ok=True)
            cfg = os.path.join(d, 'client.json')
            if not os.path.exists(cfg):
                with open(cfg, 'w') as f:
                    json.dump({'client': name, 'database': 'demo_staging_db', 'version': '3.06.0100.01'}, f, indent=2)
    for n in ('App Service Pack build_3.07.exe', 'App Custom Patch 3.7.exe'):
        fp = os.path.join(BASE_DIR, n)
        if not os.path.exists(fp):
            with open(fp, 'wb') as f:
                f.write(b'DEMO' * 1024)


if __name__ == '__main__':
    ensure_demo()
    api = Api()
    win = webview.create_window('QA DEPLOYMENT CONSOLE • QA Command Center', html=HTML_UI, js_api=api, width=1180, height=760, min_size=(960, 640))
    api._window = win
    webview.start(gui='edgechromium', private_mode=False, debug=False)












