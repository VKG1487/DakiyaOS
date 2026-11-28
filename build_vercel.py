"""
Build script to generate a self-contained, zero-download instant Vercel web app (index.html)
and static vercel.json configuration for DakiyaOS.
Eliminates slow Pyodide/Stlite browser package downloads while maintaining 100% algorithmic fidelity.
"""
import os
import json
import base64

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def read_json(rel_path: str):
    with open(os.path.join(PROJECT_ROOT, rel_path), "r", encoding="utf-8") as f:
        return json.load(f)


def read_b64(rel_path: str) -> str:
    with open(os.path.join(PROJECT_ROOT, rel_path), "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


datasets = {
    "small": read_json("data/small_dataset.json"),
    "medium": read_json("data/medium_dataset.json"),
    "large": read_json("data/large_dataset.json"),
}
benchmarks = read_json("output/benchmark_report.json")
with open(os.path.join(PROJECT_ROOT, "data/parcels_sample.csv"), "r", encoding="utf-8") as f:
    sample_csv = f.read()

favicon_b64 = read_b64("assets/dakiya_favicon.png")
banner_b64 = read_b64("assets/dakiya_banner_web.jpg")
logo_b64 = read_b64("assets/dakiya_logo_sm.jpg")
dev_b64 = read_b64("assets/developer.jpg")

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>DakiyaOS | Courier Planning System</title>
  <link rel="icon" type="image/png" href="data:image/png;base64,__FAVICON_B64__" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Merriweather:wght@400;700&family=Source+Code+Pro:wght@400;600&family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --navy: #1B365D;
      --navy-dark: #132033;
      --slate-900: #1A202C;
      --slate-700: #334155;
      --slate-600: #475569;
      --slate-500: #64748B;
      --border: #CBD5E1;
      --border-soft: #E2E8F0;
      --bg-page: #F8F9FA;
      --bg-card: #FFFFFF;
      --gold: #B7791F;
      --forest: #1E4D2B;
      --crimson: #8B1E1E;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      padding: 0;
      background-color: var(--bg-page);
      color: var(--slate-900);
      font-family: 'Source Sans 3', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      line-height: 1.5;
    }

    h1, h2, h3, h4, .serif {
      font-family: 'Merriweather', Georgia, serif;
      color: var(--navy);
      margin-top: 0;
    }

    .app-shell {
      display: flex;
      min-height: 100vh;
    }

    /* Classic Left Sidebar */
    .sidebar {
      width: 310px;
      flex-shrink: 0;
      background-color: #F1F5F9;
      border-right: 1px solid var(--border);
      padding: 20px 18px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .sidebar.hidden { display: none; }

    .sidebar-logo-wrap {
      text-align: center;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--border);
    }
    .sidebar-logo {
      width: 92px;
      height: 92px;
      border-radius: 6px;
      border: 1px solid var(--border);
      object-fit: cover;
    }
    .sidebar h3 {
      font-size: 16px;
      margin: 0 0 6px 0;
    }
    .sidebar h4 {
      font-size: 13px;
      margin: 8px 0 4px 0;
      color: var(--slate-700);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .ctrl-group {
      display: flex;
      flex-direction: column;
      gap: 5px;
    }
    .ctrl-label {
      font-size: 13px;
      font-weight: 600;
      color: var(--slate-700);
    }
    select, input[type="file"] {
      width: 100%;
      padding: 7px 9px;
      border: 1px solid var(--border);
      border-radius: 4px;
      background: #FFFFFF;
      color: var(--slate-900);
      font-size: 13px;
      font-family: inherit;
    }
    input[type="range"] {
      width: 100%;
      accent-color: var(--navy);
      cursor: pointer;
    }
    .range-val {
      font-family: 'Source Code Pro', monospace;
      font-size: 12px;
      color: var(--navy);
      font-weight: 600;
      float: right;
    }
    .check-row {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      font-weight: 600;
      color: var(--slate-700);
      cursor: pointer;
      padding: 4px 0;
    }
    .check-row input { accent-color: var(--navy); width: 16px; height: 16px; }
    .btn-secondary {
      display: inline-block;
      padding: 7px 12px;
      background: #FFFFFF;
      border: 1px solid var(--navy);
      color: var(--navy);
      border-radius: 4px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
      text-decoration: none;
    }
    .btn-secondary:hover {
      background: #EBF3FC;
    }
    .btn-primary {
      display: inline-block;
      padding: 9px 18px;
      background: var(--navy);
      color: #FFFFFF;
      border: none;
      border-radius: 4px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      text-decoration: none;
    }
    .btn-primary:hover { background: #102442; }

    .divider {
      border: none;
      border-top: 1px solid var(--border);
      margin: 4px 0;
    }

    /* Main Content Container */
    .main-area {
      flex: 1;
      min-width: 0;
      padding: 22px 28px 36px 28px;
      max-width: 1320px;
      margin: 0 auto;
    }

    /* Hero Header with Uploaded Banner Background & Matte Scrim */
    .dakiya-hero {
      border: 1px solid var(--navy);
      border-left: 6px solid var(--gold);
      border-radius: 6px;
      overflow: hidden;
      background-color: var(--navy-dark);
      background-image: url("data:image/jpeg;base64,__BANNER_B64__");
      background-size: cover;
      background-position: center;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
      margin-bottom: 16px;
    }
    .dakiya-hero-scrim {
      background-color: rgba(19, 32, 51, 0.80);
      padding: 20px 26px;
      display: flex;
      align-items: center;
      gap: 20px;
      flex-wrap: wrap;
    }
    .dakiya-logo-frame {
      width: 82px;
      height: 82px;
      border-radius: 8px;
      border: 2px solid var(--border);
      object-fit: cover;
      background: var(--navy-dark);
      flex-shrink: 0;
    }
    .hero-title {
      font-family: 'Merriweather', Georgia, serif;
      font-size: 28px;
      font-weight: 700;
      color: #FFFFFF;
      margin: 0 0 4px 0;
    }
    .hero-sub {
      font-size: 14px;
      color: #E2E8F0;
      margin: 0;
    }
    .hero-tag {
      display: inline-block;
      background-color: rgba(248, 250, 252, 0.12);
      color: #F1F5F9;
      font-size: 11px;
      font-weight: 600;
      padding: 3px 9px;
      border-radius: 3px;
      border: 1px solid rgba(203, 213, 225, 0.35);
      margin-top: 8px;
      font-family: 'Source Code Pro', monospace;
    }

    /* Top Header Navigation Bar */
    .nav-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 20px;
    }
    .nav-options {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }
    .nav-label {
      font-family: 'Merriweather', Georgia, serif;
      font-size: 13.5px;
      font-weight: 700;
      color: var(--navy);
      margin-right: 4px;
    }
    .nav-pill {
      padding: 7px 14px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: #FFFFFF;
      color: var(--slate-700);
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
    }
    .nav-pill.active {
      background: var(--navy);
      color: #FFFFFF;
      border-color: var(--navy);
    }
    .mobile-toggle {
      display: none;
      padding: 6px 12px;
      border: 1px solid var(--border);
      background: #FFFFFF;
      border-radius: 4px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }

    /* Metric Grid */
    .metrics-grid {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 20px;
    }
    .metric-card {
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-top: 3px solid var(--navy);
      border-radius: 4px;
      padding: 13px 15px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.03);
    }
    .metric-label {
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--slate-500);
      font-weight: 700;
      margin-bottom: 4px;
    }
    .metric-value {
      font-size: 21px;
      font-weight: 700;
      color: var(--navy);
      font-family: 'Merriweather', Georgia, serif;
    }
    .metric-sub {
      font-size: 11.5px;
      color: var(--slate-600);
      margin-top: 2px;
    }
    .util-bar-bg {
      width: 100%;
      height: 7px;
      background: #E2E8F0;
      border-radius: 4px;
      overflow: hidden;
      margin-top: 6px;
    }
    .util-bar-fill {
      height: 100%;
      background: var(--navy);
    }

    /* Classic Tabs */
    .tabs-bar {
      display: flex;
      border-bottom: 2px solid var(--border);
      gap: 4px;
      overflow-x: auto;
      margin-bottom: 20px;
    }
    .tab-btn {
      background: transparent;
      border: none;
      border-bottom: 3px solid transparent;
      padding: 10px 16px;
      font-size: 13.5px;
      font-weight: 600;
      color: var(--slate-600);
      cursor: pointer;
      white-space: nowrap;
      margin-bottom: -2px;
    }
    .tab-btn.active {
      color: var(--navy);
      border-bottom-color: var(--navy);
      background: #FFFFFF;
    }
    .tab-panel { display: none; }
    .tab-panel.active { display: block; }

    .phase-badge {
      background-color: #F1F5F9;
      color: #1E293B;
      border: 1px solid var(--border);
      border-left: 4px solid var(--navy);
      padding: 4px 12px;
      border-radius: 3px;
      font-size: 12px;
      font-weight: 700;
      font-family: 'Source Code Pro', monospace;
      display: inline-block;
      margin-bottom: 12px;
    }
    .classic-note {
      background-color: #FAF5EB;
      border-left: 4px solid var(--gold);
      padding: 12px 16px;
      border-radius: 0 4px 4px 0;
      font-size: 13px;
      color: #744210;
      margin: 14px 0;
    }
    .warn-box {
      background-color: #FEF3C7;
      border-left: 4px solid #D97706;
      padding: 10px 14px;
      border-radius: 4px;
      font-size: 13px;
      color: #78350F;
      margin-bottom: 16px;
    }

    .two-col {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      margin: 14px 0;
    }
    .three-col {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 14px;
      margin: 14px 0;
    }
    .box-card {
      background: #FFFFFF;
      border: 1px solid var(--border-soft);
      border-radius: 6px;
      padding: 18px 20px;
      box-shadow: 0 1px 2px rgba(0,0,0,0.02);
    }

    .formula-box {
      background: #F8FAFC;
      border: 1px solid var(--border-soft);
      padding: 10px 14px;
      border-radius: 4px;
      font-family: 'Source Code Pro', monospace;
      font-size: 12.5px;
      color: var(--navy);
      margin: 8px 0;
      overflow-x: auto;
    }

    /* Tables */
    .table-wrap {
      overflow-x: auto;
      max-height: 300px;
      border: 1px solid var(--border-soft);
      border-radius: 4px;
      background: #FFFFFF;
      margin: 10px 0 18px 0;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
    }
    th {
      background-color: #F1F5F9;
      color: var(--navy);
      text-align: left;
      padding: 8px 10px;
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      font-weight: 700;
      white-space: nowrap;
    }
    td {
      padding: 7px 10px;
      border-bottom: 1px solid #F1F5F9;
      color: var(--slate-900);
      white-space: nowrap;
    }
    tr:hover td { background-color: #F8FAFC; }

    .prio-pill {
      padding: 2px 7px;
      border-radius: 3px;
      font-size: 11px;
      font-weight: 700;
      display: inline-block;
    }
    .prio-Critical { background: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }
    .prio-High { background: #FEF3C7; color: #92400E; border: 1px solid #FCD34D; }
    .prio-Medium { background: #E0E7FF; color: #3730A3; border: 1px solid #C7D2FE; }
    .prio-Low { background: #F3F4F6; color: #4B5563; border: 1px solid #E5E7EB; }

    canvas.classic-canvas {
      width: 100%;
      height: auto;
      border: 1px solid var(--border);
      border-radius: 4px;
      background: #FDFDFC;
      display: block;
    }

    .manifest-card {
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-left: 4px solid var(--navy);
      padding: 20px;
      border-radius: 4px;
      font-family: 'Source Code Pro', monospace;
      font-size: 13px;
      line-height: 1.65;
    }

    /* Developer Page Styles */
    .dev-header-box {
      background: #F8F9FA;
      border: 1px solid var(--border);
      border-left: 5px solid var(--navy);
      padding: 20px 26px;
      border-radius: 4px;
      margin-bottom: 20px;
    }
    .dev-profile-grid {
      display: grid;
      grid-template-columns: 230px 1fr;
      gap: 20px;
      margin-bottom: 20px;
    }
    .skill-badge {
      display: inline-block;
      background: #F1F5F9;
      color: #1E293B;
      border: 1px solid var(--border);
      padding: 5px 12px;
      border-radius: 4px;
      font-size: 12px;
      font-weight: 700;
      font-family: 'Source Code Pro', monospace;
      margin: 4px 6px 4px 0;
    }
    .social-card {
      background: #FFFFFF;
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 22px 18px;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: space-between;
    }
    .social-photo {
      width: 86px;
      height: 86px;
      border-radius: 50%;
      object-fit: cover;
      border: 2px solid var(--navy);
      margin: 10px 0 12px 0;
    }

    /* Footer */
    .dev-footer {
      margin-top: 48px;
      padding: 22px 26px;
      background-color: #F8F9FA;
      border: 1px solid var(--border);
      border-top: 3px solid var(--navy);
      border-radius: 6px;
      box-shadow: 0 1px 4px rgba(0,0,0,0.03);
    }
    .footer-flex {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 16px;
    }
    .footer-left {
      display: flex;
      align-items: center;
      gap: 18px;
    }
    .footer-img {
      width: 64px;
      height: 64px;
      border-radius: 50%;
      border: 2.5px solid var(--navy);
      object-fit: cover;
    }

    @media (max-width: 980px) {
      .app-shell { flex-direction: column; }
      .sidebar { width: 100%; border-right: none; border-bottom: 1px solid var(--border); }
      .sidebar.collapsed-mobile { display: none; }
      .mobile-toggle { display: inline-block; }
      .metrics-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .two-col, .three-col, .dev-profile-grid { grid-template-columns: 1fr; }
      .main-area { padding: 16px; }
    }
  </style>
</head>
<body>
  <div class="app-shell">
    <!-- Sidebar Controls -->
    <aside id="sidebar" class="sidebar">
      <div class="sidebar-logo-wrap">
        <img src="data:image/jpeg;base64,__LOGO_B64__" class="sidebar-logo" alt="DakiyaOS Logo" />
      </div>
      <h3>DakiyaOS Dispatch Settings</h3>

      <div class="ctrl-group">
        <label class="ctrl-label" for="scenario-select">Select Problem Dataset:</label>
        <select id="scenario-select">
          <option value="small">Small Academic Scenario (8 pkgs, 5 nodes)</option>
          <option value="medium">Medium Metropolitan Scenario (25 pkgs, 12 nodes)</option>
          <option value="large">Large City-Scale Scenario (100 pkgs, 35 nodes)</option>
          <option value="csv">Upload Custom Parcel CSV</option>
        </select>
      </div>

      <div id="csv-panel" class="ctrl-group" style="display:none; background:#FFFFFF; padding:10px; border:1px solid #CBD5E1; border-radius:4px;">
        <button id="download-sample-csv" type="button" class="btn-secondary" style="margin-bottom:6px;">Download Sample CSV</button>
        <label class="ctrl-label" for="csv-input">Upload Parcel CSV:</label>
        <input type="file" id="csv-input" accept=".csv" />
        <div id="csv-status" style="font-size:12px; color:#475569; margin-top:4px;">Using sample Metropolitan pool until CSV uploaded.</div>
      </div>

      <hr class="divider" />
      <h4>Vehicle Constraints</h4>

      <div class="ctrl-group">
        <label class="ctrl-label">
          Weight Capacity (kg)
          <span class="range-val" id="weight-cap-val">15.0 kg</span>
        </label>
        <input type="range" id="weight-cap" min="5" max="150" step="1" value="15" />
      </div>

      <div class="ctrl-group">
        <label class="ctrl-label">
          Volume Capacity (L)
          <span class="range-val" id="volume-cap-val">50.0 L</span>
        </label>
        <input type="range" id="volume-cap" min="10" max="350" step="5" value="50" />
      </div>

      <hr class="divider" />
      <h4>Algorithmic Parameters</h4>

      <div class="ctrl-group">
        <label class="ctrl-label" for="sort-select">Parcel Prioritization Criterion:</label>
        <select id="sort-select">
          <option value="composite">Composite Score (Priority + Deadline + Density)</option>
          <option value="deadline">Earliest Deadline First (EDF)</option>
          <option value="priority">Strict Priority Rank (Critical &gt; High &gt; Med &gt; Low)</option>
          <option value="value_density">Value Density (Value per kg)</option>
        </select>
      </div>

      <div class="ctrl-group">
        <label class="ctrl-label" for="value-mode">Knapsack Objective Metric:</label>
        <select id="value-mode">
          <option value="composite">Maximize Multi-Criteria Priority Utility</option>
          <option value="monetary">Maximize Declared Monetary Value ($)</option>
        </select>
      </div>

      <label class="check-row">
        <input type="checkbox" id="use-2opt" checked />
        Enable 2-Opt TSP Local Search
      </label>
    </aside>

    <!-- Main Content -->
    <main class="main-area">
      <!-- Top Hero Header with Uploaded Logo & Background Banner -->
      <div class="dakiya-hero">
        <div class="dakiya-hero-scrim">
          <img src="data:image/jpeg;base64,__LOGO_B64__" class="dakiya-logo-frame" alt="DakiyaOS Logo" />
          <div>
            <h1 class="hero-title">DakiyaOS</h1>
            <p class="hero-sub">Intelligent Courier Route &amp; Packing Planning System &bull; DAA Capstone Project</p>
            <div class="hero-tag">
              Multi-Key Sorting &bull; 0/1 Knapsack DP &bull; Min-Heap Dijkstra &bull; Nearest Neighbor TSP &bull; 2-Opt Local Search
            </div>
          </div>
        </div>
      </div>

      <!-- Navigation Selector in Header -->
      <div class="nav-bar">
        <div class="nav-options">
          <span class="nav-label">Navigation:</span>
          <button type="button" class="nav-pill active" id="nav-courier">&#x1F69A; DakiyaOS Courier System</button>
          <button type="button" class="nav-pill" id="nav-developer">&#x1F468;&#x200D;&#x1F4BB; Know About Developer</button>
        </div>
        <button type="button" class="mobile-toggle" id="toggle-sidebar">&#9776; Dispatch Controls</button>
      </div>

      <!-- COURIER SYSTEM VIEW -->
      <div id="view-courier">
        <div id="warnings-box"></div>

        <!-- Top 5 Metric Cards -->
        <div class="metrics-grid">
          <div class="metric-card">
            <div class="metric-label">Parcels Selected</div>
            <div class="metric-value" id="m-selected">-</div>
            <div class="metric-sub" id="m-deferred">-</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Payload Weight</div>
            <div class="metric-value" id="m-weight">-</div>
            <div class="metric-sub" id="m-weight-sub">-</div>
            <div class="util-bar-bg"><div class="util-bar-fill" id="m-weight-bar" style="width:0%"></div></div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Route Mileage</div>
            <div class="metric-value" id="m-dist">-</div>
            <div class="metric-sub" id="m-stops">-</div>
          </div>
          <div class="metric-card">
            <div class="metric-label" id="m-util-lbl">Trip Utility (pts)</div>
            <div class="metric-value" id="m-util">-</div>
            <div class="metric-sub" id="m-util-sub">-</div>
          </div>
          <div class="metric-card">
            <div class="metric-label">Compute Latency</div>
            <div class="metric-value" id="m-time">-</div>
            <div class="metric-sub">Instant Client Engine</div>
          </div>
        </div>

        <!-- Tabs -->
        <div class="tabs-bar">
          <button type="button" class="tab-btn active" data-tab="t1">Design &amp; Planning</button>
          <button type="button" class="tab-btn" data-tab="t2">Prioritization &amp; DP Knapsack</button>
          <button type="button" class="tab-btn" data-tab="t3">Dijkstra &amp; TSP Routing</button>
          <button type="button" class="tab-btn" data-tab="t4">Performance &amp; Big-O</button>
          <button type="button" class="tab-btn" data-tab="t5">Dispatch Report &amp; Verification</button>
        </div>

        <!-- Tab 1 -->
        <section id="t1" class="tab-panel active">
          <div class="phase-badge">PHASE 1: PROBLEM DESIGN AND PLANNING</div>
          <h3>Problem Specification &amp; Mathematical Formulation</h3>
          <p>
            <strong>DakiyaOS</strong> models an integrated urban parcel distribution pipeline over parcel pool
            <code>P = {p1, ..., pN}</code> and road graph <code>G = (V, E)</code>:
            <strong>(1)</strong> Prioritize parcels by deadline urgency, tier weight, and value density;
            <strong>(2)</strong> Pack an optimal subset under weight limit <code>W_max</code> and volume limit <code>V_max</code> using 0/1 Knapsack DP;
            <strong>(3)</strong> Plan the shortest closed route via Dijkstra + Nearest Neighbor TSP + 2-Opt Local Search.
          </p>
          <div class="classic-note">
            <strong>Algorithmic Pipeline Integration:</strong>
            Multi-Key Sorting (MergeSort / QuickSort) &rarr; 0/1 Knapsack DP (Capacity Constrained Selection) &rarr; Dijkstra's Min-Heap Algorithm &rarr; Nearest Neighbor Heuristic &rarr; 2-Opt Local Search.
          </div>
          <div class="two-col">
            <div class="box-card">
              <h4>Parcel Attribute Schema</h4>
              <ul style="font-size:13px; padding-left:18px; margin:8px 0;">
                <li><strong>Identifier:</strong> Unique parcel code (e.g. <code>PKG-01</code>).</li>
                <li><strong>Destination:</strong> Delivery vertex in graph <code>V</code>.</li>
                <li><strong>Priority Tiers:</strong> Critical (4), High (3), Medium (2), Low (1).</li>
                <li><strong>Physical Limits:</strong> Deadline (h), Weight (kg), Volume (L), Value.</li>
              </ul>
              <div class="formula-box">Score(p) = 10 / (T_due + 0.5) + 5 * PriorityLevel + Value / max(w, 0.1)</div>
            </div>
            <div class="box-card">
              <h4>Road Network &amp; Vehicle Graph Design</h4>
              <ul id="graph-specs" style="font-size:13px; padding-left:18px; margin:8px 0;"></ul>
            </div>
          </div>
          <h4>Ingested Candidate Parcel Pool</h4>
          <div class="table-wrap" id="pool-table-wrap"></div>
        </section>

        <!-- Tab 2 -->
        <section id="t2" class="tab-panel">
          <div class="phase-badge">PHASE 2: PACKAGE PRIORITIZATION AND BOX FILLING</div>
          <h3>Step 2.1: Parcel Sorting Comparison</h3>
          <p style="font-size:13.5px;">Comparing Divide-and-Conquer <strong>MergeSort</strong> (stable O(N log N)) and <strong>QuickSort</strong> (3-way median-of-three) against Native Engine Sort.</p>
          <div class="three-col">
            <div class="metric-card">
              <div class="metric-label">MergeSort (Scratch)</div>
              <div class="metric-value" id="ms-time">-</div>
              <div class="metric-sub" id="ms-comp">-</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">QuickSort (3-Way Median-of-3)</div>
              <div class="metric-value" id="qs-time">-</div>
              <div class="metric-sub" id="qs-comp">-</div>
            </div>
            <div class="metric-card">
              <div class="metric-label">Native Hybrid Sort</div>
              <div class="metric-value" id="ts-time">-</div>
              <div class="metric-sub">Engine Baseline Comparator</div>
            </div>
          </div>

          <h3>Step 2.2: Dynamic Programming 0/1 Knapsack Solution</h3>
          <div class="formula-box" id="dp-formula-box">DP[i][w] = max( DP[i-1][w], DP[i-1][w - w_i] + v_i ) for w &ge; w_i</div>
          <div class="two-col">
            <div>
              <h4>Selected Parcels (Vehicle Packing Plan)</h4>
              <div class="table-wrap" id="selected-table-wrap"></div>
            </div>
            <div>
              <h4>Deferred Parcels (Next Trip Queue)</h4>
              <div class="table-wrap" id="deferred-table-wrap"></div>
            </div>
          </div>

          <h4>Dynamic Programming Matrix Inspection</h4>
          <div class="table-wrap" id="dp-table-wrap"></div>

          <div class="box-card" id="optimality-compare" style="font-size:13.5px;"></div>
        </section>

        <!-- Tab 3 -->
        <section id="t3" class="tab-panel">
          <div class="phase-badge">PHASE 3: ROUTE MAKER AND GRAPH PROCESSING</div>
          <h3>Shortest-Path Network &amp; TSP Delivery Tour</h3>
          <div class="two-col" style="grid-template-columns: 1.25fr 1fr;">
            <div>
              <h4>DakiyaOS Route Network Visualization</h4>
              <canvas id="route-canvas" class="classic-canvas" width="760" height="580"></canvas>
              <div style="display:flex; gap:14px; flex-wrap:wrap; margin-top:8px; font-size:12px; color:#334155;">
                <span><span style="display:inline-block;width:11px;height:11px;background:#1E4D2B;vertical-align:middle;margin-right:4px;"></span>Dispatch Depot</span>
                <span><span style="display:inline-block;width:11px;height:11px;background:#991B1B;border-radius:50%;vertical-align:middle;margin-right:4px;"></span>Active Delivery Stop</span>
                <span><span style="display:inline-block;width:11px;height:11px;background:#94A3B8;border-radius:50%;vertical-align:middle;margin-right:4px;"></span>Unvisited Point</span>
                <span><span style="display:inline-block;width:16px;height:3px;background:#1E3A8A;vertical-align:middle;margin-right:4px;"></span>Optimized Route</span>
              </div>
            </div>
            <div>
              <h4>TSP Route Sequence &amp; Quality</h4>
              <div class="box-card" id="route-summary-box" style="font-size:13px; margin-bottom:14px;"></div>
              <h4>Leg-by-Leg Turn Navigation</h4>
              <div class="table-wrap" id="legs-table-wrap"></div>
            </div>
          </div>
        </section>

        <!-- Tab 4 -->
        <section id="t4" class="tab-panel">
          <div class="phase-badge">PHASE 4: PERFORMANCE TESTING AND OPTIMIZATION</div>
          <h3>Algorithmic Complexity &amp; Empirical Profiling</h3>
          <div class="table-wrap" style="max-height:none;">
            <table>
              <thead>
                <tr>
                  <th>Algorithmic Stage</th>
                  <th>Primary Technique</th>
                  <th>Worst-Case Time</th>
                  <th>Average Time</th>
                  <th>Space Complexity</th>
                  <th>Guarantee</th>
                </tr>
              </thead>
              <tbody>
                <tr><td><strong>1. Package Sorting</strong></td><td>MergeSort (Divide &amp; Conquer)</td><td>O(N log N)</td><td>O(N log N)</td><td>O(N)</td><td>Stable &amp; Exact</td></tr>
                <tr><td><strong>2. Box Filling</strong></td><td>0/1 Knapsack (Dynamic Prog.)</td><td>O(N &middot; W)</td><td>O(N &middot; W)</td><td>O(N &middot; W)</td><td>Mathematically Optimal</td></tr>
                <tr><td><strong>3. Road Distances</strong></td><td>Dijkstra (Min-Heap)</td><td>O((V + E) log V)</td><td>O((V + E) log V)</td><td>O(V + E)</td><td>Exact Shortest Paths</td></tr>
                <tr><td><strong>4. Route Planning</strong></td><td>Nearest Neighbor + 2-Opt</td><td>O(K&sup2;) per pass</td><td>O(K&sup2;)</td><td>O(K)</td><td>Approximation Heuristic</td></tr>
              </tbody>
            </table>
          </div>

          <h3>Empirical Benchmark Charts</h3>
          <div class="two-col">
            <div>
              <canvas id="chart-sorting" class="classic-canvas" width="600" height="380"></canvas>
              <div style="font-size:12px; color:#64748B; text-align:center; margin:4px 0 14px 0;">Sorting Scalability: MergeSort vs QuickSort vs TimSort</div>
              <canvas id="chart-knapsack" class="classic-canvas" width="600" height="380"></canvas>
              <div style="font-size:12px; color:#64748B; text-align:center; margin:4px 0;">0/1 Knapsack DP Runtime vs Candidate Items (N)</div>
            </div>
            <div>
              <canvas id="chart-tsp" class="classic-canvas" width="600" height="380"></canvas>
              <div style="font-size:12px; color:#64748B; text-align:center; margin:4px 0 14px 0;">TSP Route Distance Quality (Nearest Neighbor vs 2-Opt)</div>
              <canvas id="chart-runtime" class="classic-canvas" width="600" height="380"></canvas>
              <div style="font-size:12px; color:#64748B; text-align:center; margin:4px 0;">Stage-by-Stage Runtime Breakdown across Scales</div>
            </div>
          </div>

          <div class="box-card" style="margin-top:16px; font-size:13px;">
            <h4>Future Scalability Improvements</h4>
            <ol style="margin:6px 0; padding-left:18px;">
              <li><strong>Space-Optimized DP Matrix:</strong> Rolling 1D/2-row arrays reduce space from O(N &middot; W) to O(W).</li>
              <li><strong>Precomputed Road Distance Matrix:</strong> Offline APSP caching with contraction hierarchies accelerates shift dispatch.</li>
              <li><strong>Multi-Vehicle Fleet Routing (CVRP):</strong> Clarke-Wright Savings &amp; Metaheuristics extend DakiyaOS across multi-van fleets.</li>
            </ol>
          </div>
        </section>

        <!-- Tab 5 -->
        <section id="t5" class="tab-panel">
          <div class="phase-badge">PHASE 5: FINAL REPORT AND DEMONSTRATION</div>
          <h3>Official DakiyaOS Dispatch Manifest &amp; Verification</h3>
          <div class="manifest-card" id="manifest-box"></div>
          <h4>Loaded Manifest Items</h4>
          <div class="table-wrap" id="manifest-table-wrap"></div>
          <h4>Capstone Verification Checklist</h4>
          <div class="two-col" style="font-size:13.5px;">
            <div class="box-card">
              <div>&#9745; Phase 1: Problem Clarity, Data Design &amp; Graph Formalism</div>
              <div>&#9745; Phase 2: MergeSort/QuickSort &amp; 0/1 Knapsack DP Table</div>
              <div>&#9745; Phase 3: Min-Heap Dijkstra &amp; TSP Nearest Neighbor + 2-Opt</div>
            </div>
            <div class="box-card">
              <div>&#9745; Phase 4: Scalability Benchmarks, Big-O Matrix &amp; Scaling Charts</div>
              <div>&#9745; Phase 5: Complete Report, Demo Traces &amp; Classic DakiyaOS UI</div>
            </div>
          </div>
          <h4>Export Manifest Artifacts</h4>
          <button type="button" id="download-json-btn" class="btn-primary">Download DakiyaOS Dispatch Summary (JSON)</button>
        </section>
      </div>

      <!-- DEVELOPER VIEW -->
      <div id="view-developer" style="display:none;">
        <div class="dev-header-box">
          <h2 style="margin:0 0 6px 0;">Know About the Developer</h2>
          <div style="font-size:13.5px; color:#4A5568;">Architect of <strong>DakiyaOS</strong> &bull; Full-Stack Engineer &bull; Algorithm Designer</div>
        </div>

        <div class="dev-profile-grid">
          <div class="box-card" style="text-align:center;">
            <img src="data:image/jpeg;base64,__DEV_B64__" style="width:100%; max-width:200px; border-radius:4px; object-fit:cover;" alt="Vibhash Kumar Giri" />
            <div style="margin-top:8px; font-size:12.5px; font-weight:700; color:#1B365D;">Vibhash Kumar Giri</div>
          </div>
          <div class="box-card">
            <h2 style="margin:0 0 6px 0;">Vibhash Kumar Giri</h2>
            <div style="font-size:14px; font-weight:600; color:#4A5568; margin-bottom:8px;">Full-Stack Software Engineer &amp; Algorithm Architect</div>
            <div style="font-size:13px; color:#4A5568; margin-bottom:12px;">
              <strong>Contact Email:</strong> <a href="mailto:vibhash1487@gmail.com" style="color:#1B365D; font-weight:600;">vibhash1487@gmail.com</a>
            </div>
            <p style="font-size:13.5px; color:#2D3748; margin:0 0 10px 0; text-align:justify;">
              I am a software engineer and computer science student passionate about designing efficient algorithmic systems, clean full-stack web applications, and structured database architectures. With a strong foundation in data structures, graph algorithms, and discrete optimization, I focus on turning complex computational challenges into practical, reliable software.
            </p>
            <p style="font-size:13.5px; color:#2D3748; margin:0; text-align:justify;">
              As the creator of <strong>DakiyaOS (Courier Planning System)</strong>, I built an integrated logistics optimization platform uniting divide-and-conquer multi-key sorting, exact 0/1 Knapsack Dynamic Programming, Dijkstra's shortest-path routing with binary min-heaps, and Nearest Neighbor + 2-Opt TSP tour refinement.
            </p>
          </div>
        </div>

        <h3>Languages &amp; Technologies</h3>
        <div class="box-card" style="margin-bottom:18px;">
          <div style="font-size:11px; text-transform:uppercase; letter-spacing:0.05em; color:#64748B; font-weight:700; margin-bottom:8px;">Technical Stack</div>
          <span class="skill-badge">Python</span>
          <span class="skill-badge">Java</span>
          <span class="skill-badge">HTML</span>
          <span class="skill-badge">CSS</span>
          <span class="skill-badge">JAVASCRIPT</span>
          <span class="skill-badge">REACT AND EXPRESS JS</span>
          <span class="skill-badge">SQL</span>
          <span class="skill-badge">Plpg SQL</span>
          <span class="skill-badge">MONGO DB</span>
        </div>

        <div class="two-col">
          <div class="box-card">
            <h4>Core Languages &amp; Problem Solving</h4>
            <p style="font-size:12.5px; color:#4A5568; margin:0;"><strong>Python &amp; Java:</strong> Algorithmic design, dynamic programming, graph algorithms, object-oriented architecture, and full-stack tooling.</p>
          </div>
          <div class="box-card">
            <h4>Relational &amp; NoSQL Databases</h4>
            <p style="font-size:12.5px; color:#4A5568; margin:0;"><strong>SQL, Plpg SQL &amp; MongoDB:</strong> Normalized schemas, ACID queries, PostgreSQL stored procedures &amp; triggers, and document aggregation pipelines.</p>
          </div>
          <div class="box-card">
            <h4>Full-Stack Web Engineering</h4>
            <p style="font-size:12.5px; color:#4A5568; margin:0;"><strong>HTML, CSS, JavaScript, React &amp; Express JS:</strong> Responsive semantic UI components, RESTful API services, and interactive client-server web apps.</p>
          </div>
          <div class="box-card">
            <h4>Algorithmic Foundations</h4>
            <p style="font-size:12.5px; color:#4A5568; margin:0;">Divide-and-conquer sorting, knapsack optimization, Dijkstra shortest-path graphs, and TSP local search heuristics.</p>
          </div>
        </div>

        <h3>Professional Profiles</h3>
        <div class="three-col">
          <div class="social-card">
            <div>
              <h4 style="color:#0A66C2; margin:0;">LinkedIn Profile</h4>
              <a href="https://www.linkedin.com/in/vibhash-kumar-giri-8a7243381/" target="_blank">
                <img src="data:image/jpeg;base64,__DEV_B64__" class="social-photo" alt="Vibhash Kumar Giri - LinkedIn" />
              </a>
              <div style="font-weight:700; color:#1B365D; font-size:14px;">Vibhash Kumar Giri</div>
              <p style="font-size:12px; color:#4A5568; margin:6px 0 0 0;">Connect for engineering roles, collaborations, and technical discussions.</p>
            </div>
            <a href="https://www.linkedin.com/in/vibhash-kumar-giri-8a7243381/" target="_blank" class="btn-primary" style="margin-top:12px;">Open LinkedIn &rarr;</a>
          </div>
          <div class="social-card">
            <div>
              <h4 style="color:#24292E; margin:0;">GitHub Repositories</h4>
              <a href="https://github.com/VKG1487" target="_blank">
                <img src="data:image/jpeg;base64,__DEV_B64__" class="social-photo" alt="Vibhash Kumar Giri - GitHub" />
              </a>
              <div style="font-weight:700; color:#1B365D; font-size:14px;">@VKG1487</div>
              <p style="font-size:12px; color:#4A5568; margin:6px 0 0 0;">Browse DakiyaOS source code, algorithm modules, and full-stack repositories.</p>
            </div>
            <a href="https://github.com/VKG1487" target="_blank" class="btn-primary" style="margin-top:12px;">Open GitHub &rarr;</a>
          </div>
          <div class="social-card">
            <div>
              <h4 style="color:#B25E00; margin:0;">LeetCode Profile</h4>
              <a href="https://leetcode.com/VKG1487" target="_blank">
                <img src="data:image/jpeg;base64,__DEV_B64__" class="social-photo" alt="Vibhash Kumar Giri - LeetCode" />
              </a>
              <div style="font-weight:700; color:#1B365D; font-size:14px;">@VKG1487</div>
              <p style="font-size:12px; color:#4A5568; margin:6px 0 0 0;">View competitive programming solutions across algorithms and data structures.</p>
            </div>
            <a href="https://leetcode.com/VKG1487" target="_blank" class="btn-primary" style="margin-top:12px;">Open LeetCode &rarr;</a>
          </div>
        </div>
      </div>

      <!-- Global Developer Profile Footer -->
      <footer class="dev-footer">
        <div style="font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:0.06em; color:#718096; margin-bottom:12px;">Developer Profile</div>
        <div class="footer-flex">
          <div class="footer-left">
            <img src="data:image/jpeg;base64,__DEV_B64__" class="footer-img" alt="Vibhash Kumar Giri" />
            <div>
              <div style="font-size:16px; font-weight:700; color:#1B365D; font-family:'Merriweather',Georgia,serif;">Vibhash Kumar Giri</div>
              <div style="font-size:12.5px; font-weight:600; color:#4A5568; margin-bottom:3px;">Lead Algorithm Developer &amp; Full-Stack Engineer</div>
              <div style="font-size:12px; color:#4A5568;">
                <strong>Email:</strong> <a href="mailto:vibhash1487@gmail.com" style="color:#1B365D; font-weight:600;">vibhash1487@gmail.com</a>
                &bull; <a href="https://www.linkedin.com/in/vibhash-kumar-giri-8a7243381/" target="_blank" style="color:#0A66C2; font-weight:600; text-decoration:none;">LinkedIn</a>
                &bull; <a href="https://github.com/VKG1487" target="_blank" style="color:#24292E; font-weight:600; text-decoration:none;">GitHub</a>
                &bull; <a href="https://leetcode.com/VKG1487" target="_blank" style="color:#B25E00; font-weight:600; text-decoration:none;">LeetCode</a>
              </div>
            </div>
          </div>
          <div style="text-align:right; font-size:12px; color:#718096;">
            <div style="font-weight:700; color:#1B365D;">DakiyaOS &bull; DAA Capstone Project</div>
            <div>Department of Computer Science &amp; Engineering</div>
          </div>
        </div>
      </footer>
    </main>
  </div>

  <script>
    const DATASETS = __DATASETS_JSON__;
    const BENCHMARKS = __BENCHMARKS_JSON__;
    const SAMPLE_CSV = __SAMPLE_CSV_JSON__;

    const PRIORITY_WEIGHTS = { Critical: 4, High: 3, Medium: 2, Low: 1 };
    let customParcels = null;
    let lastReport = null;

    function normPriority(raw) {
      const s = String(raw || "Medium").trim().toLowerCase();
      if (s === "critical") return "Critical";
      if (s === "high") return "High";
      if (s === "low") return "Low";
      return "Medium";
    }

    function enrichParcel(p) {
      const priority = normPriority(p.priority);
      const pLevel = PRIORITY_WEIGHTS[priority] || 1;
      const deadline = Math.max(0, Number(p.deadline_hours) || 0);
      const weight = Math.max(0, Number(p.weight) || 0);
      const volume = Math.max(0, Number(p.volume) || 0);
      const value = Number(p.value) || 0;
      const score = Math.round((10.0 / (deadline + 0.5) + pLevel * 5.0 + value / Math.max(weight, 0.1)) * 1000) / 1000;
      return {
        id: String(p.id),
        destination_id: String(p.destination_id).trim(),
        priority,
        priority_level: pLevel,
        deadline_hours: deadline,
        weight,
        volume,
        value,
        composite_score: score,
        description: String(p.description || "")
      };
    }

    function compareTuples(a, b) {
      if (Array.isArray(a)) {
        for (let i = 0; i < a.length; i++) {
          if (a[i] < b[i]) return -1;
          if (a[i] > b[i]) return 1;
        }
        return 0;
      }
      return a < b ? -1 : a > b ? 1 : 0;
    }

    function getSortKeyFn(criterion) {
      if (criterion === "deadline") return (p) => [p.deadline_hours, -p.priority_level, -p.value];
      if (criterion === "priority") return (p) => [-p.priority_level, p.deadline_hours, -p.value];
      if (criterion === "value_density") return (p) => -(p.value / Math.max(p.weight, 0.1));
      return (p) => -p.composite_score;
    }

    function runMergeSort(items, keyFn) {
      let comps = 0;
      function merge(l, r) {
        const out = [];
        let i = 0, j = 0;
        while (i < l.length && j < r.length) {
          comps++;
          if (compareTuples(keyFn(l[i]), keyFn(r[j])) <= 0) out.push(l[i++]);
          else out.push(r[j++]);
        }
        while (i < l.length) out.push(l[i++]);
        while (j < r.length) out.push(r[j++]);
        return out;
      }
      function sort(arr) {
        if (arr.length <= 1) return arr;
        const mid = arr.length >> 1;
        return merge(sort(arr.slice(0, mid)), sort(arr.slice(mid)));
      }
      const t0 = performance.now();
      const sorted = sort([...items]);
      return { sorted, comps, ms: +(performance.now() - t0).toFixed(4) };
    }

    function runQuickSort3Way(items, keyFn) {
      let comps = 0;
      const arr = [...items];
      function med3(lo, hi) {
        const mid = (lo + hi) >> 1;
        const a = keyFn(arr[lo]), b = keyFn(arr[mid]), c = keyFn(arr[hi]);
        comps += 2;
        if ((compareTuples(a, b) <= 0 && compareTuples(b, c) <= 0) || (compareTuples(c, b) <= 0 && compareTuples(b, a) <= 0)) return mid;
        if ((compareTuples(b, a) <= 0 && compareTuples(a, c) <= 0) || (compareTuples(c, a) <= 0 && compareTuples(a, b) <= 0)) return lo;
        return hi;
      }
      function qsort(lo, hi) {
        while (lo < hi) {
          const pIdx = med3(lo, hi);
          [arr[lo], arr[pIdx]] = [arr[pIdx], arr[lo]];
          const pVal = keyFn(arr[lo]);
          let lt = lo, gt = hi, i = lo + 1;
          while (i <= gt) {
            comps++;
            const cmp = compareTuples(keyFn(arr[i]), pVal);
            if (cmp < 0) { [arr[lt], arr[i]] = [arr[i], arr[lt]]; lt++; i++; }
            else if (cmp > 0) { [arr[i], arr[gt]] = [arr[gt], arr[i]]; gt--; }
            else i++;
          }
          if (lt - lo < hi - gt) { qsort(lo, lt - 1); lo = gt + 1; }
          else { qsort(gt + 1, hi); hi = lt - 1; }
        }
      }
      const t0 = performance.now();
      if (arr.length > 1) qsort(0, arr.length - 1);
      return { sorted: arr, comps, ms: +(performance.now() - t0).toFixed(4) };
    }

    function parcelObjVal(p, valueMode) {
      return valueMode === "monetary" ? p.value : p.composite_score;
    }

    function solveKnapsackDP(parcels, weightCap, volumeCap, valueMode) {
      const t0 = performance.now();
      const hasFrac = (Math.abs(weightCap - Math.round(weightCap)) > 1e-6) || parcels.some(p => Math.abs(p.weight - Math.round(p.weight)) > 1e-6);
      const scale = (hasFrac && weightCap * 10 <= 2500) ? 10 : 1;
      const scaledCap = Math.floor(Math.round(weightCap * scale * 1e4) / 1e4);

      if (!parcels.length || scaledCap <= 0 || (volumeCap !== null && volumeCap <= 0)) {
        return { selected: [], unselected: [...parcels], totalWeight: 0, totalVolume: 0, totalValue: 0, dp: [[0]], weightLabels: [0], itemLabels: ["Base (0 items)"], scale, ms: +(performance.now() - t0).toFixed(4) };
      }

      const n = parcels.length;
      const weights = parcels.map(p => Math.max(1, Math.ceil(Math.round(p.weight * scale * 1e4) / 1e4)));
      const values = parcels.map(p => Math.round(parcelObjVal(p, valueMode) * 100) / 100);

      const dp = Array.from({ length: n + 1 }, () => new Array(scaledCap + 1).fill(0));
      for (let i = 1; i <= n; i++) {
        const wi = weights[i - 1], vi = values[i - 1];
        const prev = dp[i - 1], curr = dp[i];
        for (let w = 0; w <= scaledCap; w++) {
          curr[w] = w < wi ? prev[w] : Math.round(Math.max(prev[w], prev[w - wi] + vi) * 100) / 100;
        }
      }

      const selIndices = [];
      let currW = scaledCap;
      for (let i = n; i >= 1; i--) {
        const wi = weights[i - 1];
        if (currW >= wi && Math.abs(dp[i][currW] - dp[i - 1][currW]) > 1e-6) {
          selIndices.push(i - 1);
          currW -= wi;
        }
      }
      selIndices.reverse();
      const selSet = new Set(selIndices);
      let selected = selIndices.map(i => parcels[i]);
      let unselected = parcels.filter((_, idx) => !selSet.has(idx));

      let totW = selected.reduce((s, p) => s + p.weight, 0);
      if (totW > weightCap + 1e-9) {
        selected.sort((a, b) => (parcelObjVal(a, valueMode) / Math.max(a.weight, 0.1)) - (parcelObjVal(b, valueMode) / Math.max(b.weight, 0.1)));
        while (totW > weightCap + 1e-9 && selected.length) {
          const drop = selected.shift();
          unselected.push(drop);
          totW -= drop.weight;
        }
      }

      if (volumeCap > 0) {
        let totV = selected.reduce((s, p) => s + p.volume, 0);
        if (totV > volumeCap + 1e-9) {
          selected.sort((a, b) => (parcelObjVal(a, valueMode) / Math.max(a.volume, 0.1)) - (parcelObjVal(b, valueMode) / Math.max(b.volume, 0.1)));
          while (totV > volumeCap + 1e-9 && selected.length) {
            const drop = selected.shift();
            unselected.push(drop);
            totV -= drop.volume;
          }
        }
      }

      const finalW = Math.round(selected.reduce((s, p) => s + p.weight, 0) * 100) / 100;
      const finalV = Math.round(selected.reduce((s, p) => s + p.volume, 0) * 100) / 100;
      const finalVal = Math.round(selected.reduce((s, p) => s + parcelObjVal(p, valueMode), 0) * 100) / 100;
      const itemLabels = ["Base (0 items)"].concat(parcels.map(p => `${p.id} (${p.weight}kg)`));
      const weightLabels = Array.from({ length: scaledCap + 1 }, (_, idx) => idx);

      return { selected, unselected, totalWeight: finalW, totalVolume: finalV, totalValue: finalVal, dp, weightLabels, itemLabels, scale, ms: +(performance.now() - t0).toFixed(4) };
    }

    function solveFractionalBound(parcels, weightCap, valueMode) {
      if (weightCap <= 0 || !parcels.length) return 0;
      const sorted = [...parcels].sort((a, b) => (parcelObjVal(b, valueMode) / Math.max(b.weight, 0.1)) - (parcelObjVal(a, valueMode) / Math.max(a.weight, 0.1)));
      let rem = weightCap, tot = 0;
      for (const p of sorted) {
        const val = parcelObjVal(p, valueMode);
        if (rem <= 1e-9) break;
        if (p.weight <= rem + 1e-9) { tot += val; rem = Math.max(0, rem - p.weight); }
        else { tot += val * (rem / Math.max(p.weight, 1e-6)); rem = 0; }
      }
      return Math.round(tot * 100) / 100;
    }

    class MinHeap {
      constructor() { this.h = []; }
      push(item) {
        this.h.push(item);
        let i = this.h.length - 1;
        while (i > 0) {
          const p = (i - 1) >> 1;
          if (this.h[p][0] <= this.h[i][0]) break;
          [this.h[p], this.h[i]] = [this.h[i], this.h[p]];
          i = p;
        }
      }
      pop() {
        const top = this.h[0];
        const last = this.h.pop();
        if (this.h.length) {
          this.h[0] = last;
          let i = 0;
          while (true) {
            let l = 2 * i + 1, r = 2 * i + 2, m = i;
            if (l < this.h.length && this.h[l][0] < this.h[m][0]) m = l;
            if (r < this.h.length && this.h[r][0] < this.h[m][0]) m = r;
            if (m === i) break;
            [this.h[i], this.h[m]] = [this.h[m], this.h[i]];
            i = m;
          }
        }
        return top;
      }
      get size() { return this.h.length; }
    }

    function runDijkstra(nodesMap, adjMap, src) {
      const dists = {}, preds = {}, visited = new Set();
      for (const id of Object.keys(nodesMap)) { dists[id] = Infinity; preds[id] = null; }
      for (const id of Object.keys(adjMap)) { if (!(id in dists)) { dists[id] = Infinity; preds[id] = null; } }
      dists[src] = 0;
      const pq = new MinHeap();
      pq.push([0, src]);
      while (pq.size > 0) {
        const [d, u] = pq.pop();
        if (visited.has(u)) continue;
        visited.add(u);
        for (const [v, w] of (adjMap[u] || [])) {
          const nd = d + w;
          if (nd < (dists[v] ?? Infinity)) {
            dists[v] = nd;
            preds[v] = u;
            pq.push([nd, v]);
          }
        }
      }
      return { dists, preds };
    }

    function reconstructPath(src, dst, preds) {
      if (src === dst) return [src];
      const path = [];
      let curr = dst;
      while (curr !== null && curr !== undefined) {
        path.push(curr);
        if (curr === src) break;
        curr = preds[curr];
      }
      path.reverse();
      return path.length && path[0] === src ? path : [];
    }

    function solveRoute(scenario, selectedParcels, use2Opt) {
      const t0 = performance.now();
      const nodesMap = {}, adjMap = {};
      for (const n of scenario.nodes) { nodesMap[n.id] = n; adjMap[n.id] = []; }
      for (const e of scenario.edges) {
        if (!adjMap[e.source]) adjMap[e.source] = [];
        if (!adjMap[e.destination]) adjMap[e.destination] = [];
        adjMap[e.source].push([e.destination, e.distance]);
        if (e.bidirectional !== false) adjMap[e.destination].push([e.source, e.distance]);
      }

      const depotId = scenario.depot_id || scenario.nodes[0]?.id;
      const destSet = new Set();
      for (const p of selectedParcels) {
        if (nodesMap[p.destination_id] && p.destination_id !== depotId) destSet.add(p.destination_id);
      }
      const dests = Array.from(destSet).sort();
      if (!dests.length) {
        return { tour: [depotId], nnDist: 0, finalDist: 0, saved: 0, pct: 0, iters: 0, legs: [], unreachable: [], nodesMap, edges: scenario.edges, depotId, ms: +(performance.now() - t0).toFixed(4) };
      }

      const req = [depotId, ...dests];
      const distMatrix = {}, pathMatrix = {};
      for (const u of req) {
        const { dists, preds } = runDijkstra(nodesMap, adjMap, u);
        distMatrix[u] = {}; pathMatrix[u] = {};
        for (const v of req) {
          distMatrix[u][v] = Number.isFinite(dists[v]) ? Math.round(dists[v] * 1000) / 1000 : Infinity;
          pathMatrix[u][v] = reconstructPath(u, v, preds);
        }
      }

      const reachable = dests.filter(d => Number.isFinite(distMatrix[depotId][d]) && Number.isFinite(distMatrix[d][depotId]));
      const unreachable = dests.filter(d => !reachable.includes(d));
      if (!reachable.length) {
        return { tour: [depotId], nnDist: 0, finalDist: 0, saved: 0, pct: 0, iters: 0, legs: [], unreachable, nodesMap, edges: scenario.edges, depotId, ms: +(performance.now() - t0).toFixed(4) };
      }

      const unvisited = new Set(reachable);
      const nnTour = [depotId];
      let curr = depotId;
      while (unvisited.size > 0) {
        let bestN = null, bestD = Infinity;
        for (const cand of unvisited) {
          if (distMatrix[curr][cand] < bestD) { bestD = distMatrix[curr][cand]; bestN = cand; }
        }
        nnTour.push(bestN);
        unvisited.delete(bestN);
        curr = bestN;
      }
      nnTour.push(depotId);

      const rawDist = (t) => {
        let s = 0;
        for (let i = 0; i < t.length - 1; i++) s += distMatrix[t[i]][t[i + 1]];
        return s;
      };
      const nnDist = Math.round(rawDist(nnTour) * 100) / 100;

      let bestTour = [...nnTour];
      let bestRaw = rawDist(bestTour);
      let iters = 0;
      if (use2Opt && reachable.length >= 3) {
        let improved = true;
        while (improved && iters < 500) {
          improved = false;
          iters++;
          for (let i = 1; i < bestTour.length - 2; i++) {
            for (let j = i + 1; j < bestTour.length - 1; j++) {
              const cand = [...bestTour.slice(0, i), ...bestTour.slice(i, j + 1).reverse(), ...bestTour.slice(j + 1)];
              const cd = rawDist(cand);
              if (cd < bestRaw - 1e-4) {
                bestTour = cand;
                bestRaw = cd;
                improved = true;
                break;
              }
            }
            if (improved) break;
          }
        }
      }

      const finalDist = Math.round(bestRaw * 100) / 100;
      const saved = Math.round(Math.max(0, nnDist - finalDist) * 100) / 100;
      const pct = nnDist > finalDist ? Math.round(((nnDist - finalDist) / Math.max(nnDist, 1e-6)) * 10000) / 100 : 0;

      const byDest = {};
      for (const p of selectedParcels) { (byDest[p.destination_id] = byDest[p.destination_id] || []).push(p); }
      const legs = [];
      for (let i = 0; i < bestTour.length - 1; i++) {
        const u = bestTour[i], v = bestTour[i + 1];
        const deliv = v !== depotId ? (byDest[v] || []) : [];
        legs.push({
          leg: i + 1, from: u, to: v,
          distKm: Math.round(distMatrix[u][v] * 100) / 100,
          roadPath: pathMatrix[u][v] || [u, v],
          deliveredCount: deliv.length
        });
      }

      return { tour: bestTour, nnDist, finalDist, saved, pct, iters, legs, unreachable, nodesMap, edges: scenario.edges, depotId, ms: +(performance.now() - t0).toFixed(4) };
    }

    function escapeHtml(s) {
      return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    }

    function renderParcelTable(containerId, parcels, cols) {
      const wrap = document.getElementById(containerId);
      if (!parcels.length) {
        wrap.innerHTML = `<div style="padding:14px; font-size:13px; color:#64748B;">No parcels in this set.</div>`;
        return;
      }
      const labels = { id: "Parcel ID", destination_id: "Destination", priority: "Priority", deadline_hours: "Deadline (h)", weight: "Weight (kg)", volume: "Volume (L)", value: "Value", composite_score: "Score", description: "Description" };
      let html = `<table><thead><tr>${cols.map(c => `<th>${labels[c] || c}</th>`).join("")}</tr></thead><tbody>`;
      for (const p of parcels) {
        html += `<tr>${cols.map(c => {
          if (c === "priority") return `<td><span class="prio-pill prio-${escapeHtml(p.priority)}">${escapeHtml(p.priority)}</span></td>`;
          return `<td>${escapeHtml(p[c])}</td>`;
        }).join("")}</tr>`;
      }
      html += `</tbody></table>`;
      wrap.innerHTML = html;
    }

    function renderDpTable(knapsackRes) {
      const wrap = document.getElementById("dp-table-wrap");
      const { dp, weightLabels, itemLabels, scale } = knapsackRes;
      let colIdxs = weightLabels.map((_, i) => i);
      if (colIdxs.length > 18) {
        const step = Math.max(1, Math.floor(colIdxs.length / 18));
        colIdxs = colIdxs.filter((_, idx) => idx % step === 0);
        if (colIdxs[colIdxs.length - 1] !== weightLabels.length - 1) colIdxs.push(weightLabels.length - 1);
      }
      let html = `<table><thead><tr><th>Item Stage</th>${colIdxs.map(ci => `<th>${(weightLabels[ci] / scale).toFixed(1)}kg</th>`).join("")}</tr></thead><tbody>`;
      for (let r = 0; r < dp.length; r++) {
        html += `<tr><td><strong>${escapeHtml(itemLabels[r])}</strong></td>${colIdxs.map(ci => `<td>${dp[r][ci].toFixed(2)}</td>`).join("")}</tr>`;
      }
      html += `</tbody></table>`;
      wrap.innerHTML = html;
    }

    function drawRouteMap(routeRes, selectedParcels) {
      const canvas = document.getElementById("route-canvas");
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      ctx.fillStyle = "#F8F9FA";
      ctx.fillRect(0, 0, W, H);

      const nodes = Object.values(routeRes.nodesMap);
      if (!nodes.length) return;
      let minX = Math.min(...nodes.map(n => n.x)), maxX = Math.max(...nodes.map(n => n.x));
      let minY = Math.min(...nodes.map(n => n.y)), maxY = Math.max(...nodes.map(n => n.y));
      if (maxX === minX) { minX -= 5; maxX += 5; }
      if (maxY === minY) { minY -= 5; maxY += 5; }
      const padX = (maxX - minX) * 0.16, padY = (maxY - minY) * 0.16;
      minX -= padX; maxX += padX; minY -= padY; maxY += padY;

      const margin = { t: 54, b: 40, l: 42, r: 30 };
      const px = (x) => margin.l + ((x - minX) / (maxX - minX)) * (W - margin.l - margin.r);
      const py = (y) => (H - margin.b) - ((y - minY) / (maxY - minY)) * (H - margin.t - margin.b);

      // Subtle Grid
      ctx.strokeStyle = "#E2E8F0";
      ctx.lineWidth = 1;
      for (let g = 0; g <= 5; g++) {
        const gx = margin.l + (g / 5) * (W - margin.l - margin.r);
        const gy = margin.t + (g / 5) * (H - margin.t - margin.b);
        ctx.beginPath(); ctx.moveTo(gx, margin.t); ctx.lineTo(gx, H - margin.b); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(margin.l, gy); ctx.lineTo(W - margin.r, gy); ctx.stroke();
      }

      // Dashed road edges
      ctx.save();
      ctx.strokeStyle = "#CBD5E1";
      ctx.lineWidth = 1.2;
      ctx.setLineDash([5, 4]);
      for (const e of routeRes.edges) {
        const u = routeRes.nodesMap[e.source], v = routeRes.nodesMap[e.destination];
        if (u && v) { ctx.beginPath(); ctx.moveTo(px(u.x), py(u.y)); ctx.lineTo(px(v.x), py(v.y)); ctx.stroke(); }
      }
      ctx.restore();

      // Active tour directed arrows + leg tags
      const tour = routeRes.tour;
      for (let i = 0; i < tour.length - 1; i++) {
        const u = routeRes.nodesMap[tour[i]], v = routeRes.nodesMap[tour[i + 1]];
        if (!u || !v) continue;
        const x1 = px(u.x), y1 = py(u.y), x2 = px(v.x), y2 = py(v.y);
        ctx.strokeStyle = "#1E3A8A";
        ctx.lineWidth = 2.4;
        ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();

        const ang = Math.atan2(y2 - y1, x2 - x1);
        const ax = x2 - Math.cos(ang) * 11, ay = y2 - Math.sin(ang) * 11;
        ctx.fillStyle = "#1E3A8A";
        ctx.beginPath();
        ctx.moveTo(ax, ay);
        ctx.lineTo(ax - 10 * Math.cos(ang - 0.35), ay - 10 * Math.sin(ang - 0.35));
        ctx.lineTo(ax - 10 * Math.cos(ang + 0.35), ay - 10 * Math.sin(ang + 0.35));
        ctx.closePath();
        ctx.fill();

        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
        ctx.fillStyle = "#FFFFFF";
        ctx.strokeStyle = "#93C5FD";
        ctx.lineWidth = 1;
        ctx.fillRect(mx - 12, my - 9, 24, 18);
        ctx.strokeRect(mx - 12, my - 9, 24, 18);
        ctx.fillStyle = "#1E3A8A";
        ctx.font = "bold 10px 'Source Code Pro', monospace";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(`#${i + 1}`, mx, my);
      }

      // Nodes
      const activeSet = new Set(selectedParcels.map(p => p.destination_id));
      for (const n of nodes) {
        const x = px(n.x), y = py(n.y);
        ctx.textAlign = "center";
        ctx.textBaseline = "bottom";
        if (n.is_depot || n.id === routeRes.depotId) {
          ctx.fillStyle = "#1E4D2B";
          ctx.strokeStyle = "#0D2818";
          ctx.lineWidth = 2;
          ctx.fillRect(x - 8, y - 8, 16, 16);
          ctx.strokeRect(x - 8, y - 8, 16, 16);
          ctx.font = "bold 11px Georgia, serif";
          ctx.fillText(`DEPOT: ${n.name}`, x, y - 12);
        } else if (activeSet.has(n.id)) {
          ctx.fillStyle = "#991B1B";
          ctx.strokeStyle = "#450A0A";
          ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.arc(x, y, 7, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
          ctx.fillStyle = "#7F1D1D";
          ctx.font = "bold 11px Georgia, serif";
          ctx.fillText(n.id, x, y - 10);
        } else {
          ctx.fillStyle = "#94A3B8";
          ctx.beginPath(); ctx.arc(x, y, 4.5, 0, Math.PI * 2); ctx.fill();
          ctx.fillStyle = "#64748B";
          ctx.font = "10px sans-serif";
          ctx.fillText(n.id, x, y - 8);
        }
      }

      // Header Banner on Canvas
      ctx.fillStyle = "#1E293B";
      ctx.font = "bold 14px Georgia, serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(`DakiyaOS Delivery Route (${routeRes.finalDist.toFixed(2)} km | ${Math.max(0, tour.length - 1)} legs | ${selectedParcels.length} pkgs)`, W / 2, 14);
    }

    function drawLineChart(canvasId, title, xLabels, seriesList, yLabel) {
      const c = document.getElementById(canvasId);
      const ctx = c.getContext("2d");
      const W = c.width, H = c.height;
      ctx.fillStyle = "#F8F9FA";
      ctx.fillRect(0, 0, W, H);
      const m = { t: 44, r: 24, b: 46, l: 56 };
      const pw = W - m.l - m.r, ph = H - m.t - m.b;

      const allVals = seriesList.flatMap(s => s.data);
      const maxY = Math.max(0.1, ...allVals) * 1.15;

      // Grid & Axes
      ctx.strokeStyle = "#CBD5E1";
      ctx.lineWidth = 1;
      for (let g = 0; g <= 4; g++) {
        const y = m.t + (g / 4) * ph;
        ctx.beginPath(); ctx.moveTo(m.l, y); ctx.lineTo(W - m.r, y); ctx.stroke();
        ctx.fillStyle = "#475569";
        ctx.font = "11px 'Source Code Pro', monospace";
        ctx.textAlign = "right";
        ctx.textBaseline = "middle";
        const val = maxY * (1 - g / 4);
        ctx.fillText(val >= 10 ? val.toFixed(1) : val.toFixed(2), m.l - 8, y);
      }

      for (let i = 0; i < xLabels.length; i++) {
        const x = m.l + (i / Math.max(1, xLabels.length - 1)) * pw;
        ctx.fillStyle = "#475569";
        ctx.font = "11px 'Source Code Pro', monospace";
        ctx.textAlign = "center";
        ctx.textBaseline = "top";
        ctx.fillText(String(xLabels[i]), x, H - m.b + 8);
      }

      // Lines
      for (const s of seriesList) {
        ctx.strokeStyle = s.color;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        s.data.forEach((v, idx) => {
          const x = m.l + (idx / Math.max(1, xLabels.length - 1)) * pw;
          const y = m.t + (1 - v / maxY) * ph;
          if (idx === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.stroke();
        s.data.forEach((v, idx) => {
          const x = m.l + (idx / Math.max(1, xLabels.length - 1)) * pw;
          const y = m.t + (1 - v / maxY) * ph;
          ctx.fillStyle = s.color;
          ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fill();
        });
      }

      // Title & Legend
      ctx.fillStyle = "#1B365D";
      ctx.font = "bold 13px Georgia, serif";
      ctx.textAlign = "left";
      ctx.textBaseline = "top";
      ctx.fillText(title, m.l, 12);

      let lx = m.l;
      ctx.font = "11px sans-serif";
      for (const s of seriesList) {
        ctx.fillStyle = s.color;
        ctx.fillRect(lx, 30, 12, 3);
        ctx.fillStyle = "#334155";
        ctx.fillText(s.label, lx + 16, 26);
        lx += ctx.measureText(s.label).width + 32;
      }
    }

    function drawBarChart(canvasId, title) {
      const c = document.getElementById(canvasId);
      const ctx = c.getContext("2d");
      const W = c.width, H = c.height;
      ctx.fillStyle = "#F8F9FA";
      ctx.fillRect(0, 0, W, H);
      const m = { t: 48, r: 24, b: 48, l: 56 };
      const pw = W - m.l - m.r, ph = H - m.t - m.b;

      const scens = BENCHMARKS.scenarios;
      const maxVal = Math.max(1, ...scens.flatMap(s => [s.runtimes_ms.sorting, s.runtimes_ms.knapsack_dp, s.runtimes_ms.tsp_routing])) * 1.15;

      ctx.strokeStyle = "#CBD5E1";
      ctx.lineWidth = 1;
      for (let g = 0; g <= 4; g++) {
        const y = m.t + (g / 4) * ph;
        ctx.beginPath(); ctx.moveTo(m.l, y); ctx.lineTo(W - m.r, y); ctx.stroke();
        ctx.fillStyle = "#475569";
        ctx.font = "11px 'Source Code Pro', monospace";
        ctx.textAlign = "right";
        ctx.textBaseline = "middle";
        ctx.fillText((maxVal * (1 - g / 4)).toFixed(1), m.l - 8, y);
      }

      const colors = ["#1B365D", "#8B0000", "#2D5A27"];
      const keys = ["sorting", "knapsack_dp", "tsp_routing"];
      const labels = ["Small (8)", "Medium (25)", "Large (100)"];
      const gw = pw / scens.length;
      const bw = gw * 0.22;

      scens.forEach((sc, gi) => {
        const cx = m.l + gi * gw + gw / 2;
        keys.forEach((k, bi) => {
          const val = sc.runtimes_ms[k];
          const bh = (val / maxVal) * ph;
          const bx = cx + (bi - 1.5) * (bw + 3);
          ctx.fillStyle = colors[bi];
          ctx.fillRect(bx, m.t + ph - bh, bw, bh);
        });
        ctx.fillStyle = "#334155";
        ctx.font = "11px 'Source Code Pro', monospace";
        ctx.textAlign = "center";
        ctx.textBaseline = "top";
        ctx.fillText(labels[gi], cx, H - m.b + 10);
      });

      ctx.fillStyle = "#1B365D";
      ctx.font = "bold 13px Georgia, serif";
      ctx.textAlign = "left";
      ctx.fillText(title, m.l, 12);

      const leg = [["Sorting", "#1B365D"], ["0/1 DP Knapsack", "#8B0000"], ["Dijkstra + TSP", "#2D5A27"]];
      let lx = m.l;
      ctx.font = "11px sans-serif";
      for (const [txt, col] of leg) {
        ctx.fillStyle = col; ctx.fillRect(lx, 30, 10, 10);
        ctx.fillStyle = "#334155"; ctx.fillText(txt, lx + 14, 30);
        lx += ctx.measureText(txt).width + 28;
      }
    }

    function renderAllCharts() {
      const b = BENCHMARKS;
      drawLineChart("chart-sorting", "Sorting Scalability (ms)", b.sorting.sizes, [
        { label: "MergeSort", data: b.sorting.mergesort_times_ms, color: "#1B365D" },
        { label: "QuickSort", data: b.sorting.quicksort_times_ms, color: "#8B0000" },
        { label: "TimSort", data: b.sorting.timsort_times_ms, color: "#2D5A27" }
      ], "ms");
      drawLineChart("chart-knapsack", "0/1 Knapsack DP Runtime (ms)", b.knapsack_dp.n_items, [
        { label: "DP Fill Time (ms)", data: b.knapsack_dp.runtimes_ms, color: "#1B365D" }
      ], "ms");
      drawLineChart("chart-tsp", "TSP Route Distance: NN vs 2-Opt (km)", b.tsp_routing.k_stops, [
        { label: "Nearest Neighbor (km)", data: b.tsp_routing.nn_distances_km, color: "#8B0000" },
        { label: "2-Opt Optimized (km)", data: b.tsp_routing.opt2_distances_km, color: "#1B365D" }
      ], "km");
      drawBarChart("chart-runtime", "Stage-by-Stage Execution Latency (ms)");
    }

    function getActiveScenario() {
      const choice = document.getElementById("scenario-select").value;
      if (choice === "csv") {
        const base = JSON.parse(JSON.stringify(DATASETS.medium));
        if (customParcels && customParcels.length) base.parcels = customParcels;
        return base;
      }
      return DATASETS[choice];
    }

    function updateDashboard() {
      const scenario = getActiveScenario();
      const weightCap = parseFloat(document.getElementById("weight-cap").value);
      const volumeCap = parseFloat(document.getElementById("volume-cap").value);
      const sortCrit = document.getElementById("sort-select").value;
      const valMode = document.getElementById("value-mode").value;
      const use2Opt = document.getElementById("use-2opt").checked;

      document.getElementById("weight-cap-val").textContent = `${weightCap.toFixed(1)} kg`;
      document.getElementById("volume-cap-val").textContent = `${volumeCap.toFixed(1)} L`;

      const tStart = performance.now();
      const parcels = scenario.parcels.map(enrichParcel);
      const keyFn = getSortKeyFn(sortCrit);

      const msRes = runMergeSort(parcels, keyFn);
      const qsRes = runQuickSort3Way(parcels, keyFn);
      const tNative0 = performance.now();
      [...parcels].sort((a, b) => compareTuples(keyFn(a), keyFn(b)));
      const nativeMs = +(performance.now() - tNative0).toFixed(4);

      const dpRes = solveKnapsackDP(msRes.sorted, weightCap, volumeCap, valMode);
      const fracBound = solveFractionalBound(msRes.sorted, weightCap, valMode);
      const routeRes = solveRoute(scenario, dpRes.selected, use2Opt);
      const totalMs = +(performance.now() - tStart).toFixed(3);

      const knownNodes = new Set(scenario.nodes.map(n => n.id));
      const missingDests = Array.from(new Set(parcels.filter(p => !knownNodes.has(p.destination_id)).map(p => p.destination_id))).sort();

      // Warnings
      const warnBox = document.getElementById("warnings-box");
      let warnHtml = "";
      if (missingDests.length) warnHtml += `<div class="warn-box">Note: Unknown destination ID(s) omitted from road routing: <strong>${escapeHtml(missingDests.join(", "))}</strong></div>`;
      if (routeRes.unreachable.length) warnHtml += `<div class="warn-box">Unreachable nodes omitted from tour: <strong>${escapeHtml(routeRes.unreachable.join(", "))}</strong></div>`;
      warnBox.innerHTML = warnHtml;

      // Top Metrics
      const utilPct = weightCap > 0 ? Math.round((dpRes.totalWeight / weightCap) * 1000) / 10 : 0;
      const volPct = volumeCap > 0 ? Math.round((dpRes.totalVolume / volumeCap) * 1000) / 10 : 0;
      document.getElementById("m-selected").innerHTML = `${dpRes.selected.length} <span style="font-size:14px;color:#64748B">/ ${parcels.length}</span>`;
      document.getElementById("m-deferred").textContent = `${dpRes.unselected.length} deferred to next trip`;
      document.getElementById("m-weight").innerHTML = `${dpRes.totalWeight.toFixed(1)} <span style="font-size:14px;color:#64748B">kg</span>`;
      document.getElementById("m-weight-sub").textContent = `${utilPct}% of ${weightCap.toFixed(1)} kg max`;
      document.getElementById("m-weight-bar").style.width = `${Math.min(100, utilPct)}%`;
      document.getElementById("m-dist").innerHTML = `${routeRes.finalDist.toFixed(1)} <span style="font-size:14px;color:#64748B">km</span>`;
      document.getElementById("m-stops").textContent = `${Math.max(0, routeRes.tour.length - 1)} route legs planned`;
      document.getElementById("m-util-lbl").textContent = `Trip Utility (${valMode === "monetary" ? "$" : "pts"})`;
      document.getElementById("m-util").textContent = dpRes.totalValue.toFixed(1);
      document.getElementById("m-util-sub").textContent = `0/1 DP Optimum (${(1 / dpRes.scale).toFixed(1)} kg grid)`;
      document.getElementById("m-time").innerHTML = `${totalMs.toFixed(2)} <span style="font-size:14px;color:#64748B">ms</span>`;

      // Tab 1
      const depotNode = routeRes.nodesMap[routeRes.depotId];
      document.getElementById("graph-specs").innerHTML = `
        <li><strong>Logistics Hub (Depot):</strong> <code>${escapeHtml(routeRes.depotId)}</code> (${escapeHtml(depotNode ? depotNode.name : "N/A")})</li>
        <li><strong>Total Registered Locations:</strong> <code>${scenario.nodes.length}</code> delivery nodes</li>
        <li><strong>Graph Structure:</strong> Adjacency List <code>G = (V, E)</code></li>
        <li><strong>Road Segments:</strong> <code>${scenario.edges.length}</code> weighted physical segments</li>
        <li><strong>Vehicle Payload Limits:</strong> <code>W_max = ${weightCap.toFixed(1)} kg</code> | <code>V_max = ${volumeCap.toFixed(1)} L</code></li>
      `;
      renderParcelTable("pool-table-wrap", parcels, ["id", "destination_id", "priority", "deadline_hours", "weight", "volume", "value", "composite_score", "description"]);

      // Tab 2
      document.getElementById("ms-time").innerHTML = `${msRes.ms.toFixed(4)} <span style="font-size:14px;color:#64748B">ms</span>`;
      document.getElementById("ms-comp").textContent = `${msRes.comps} comparisons | Stable O(N log N)`;
      document.getElementById("qs-time").innerHTML = `${qsRes.ms.toFixed(4)} <span style="font-size:14px;color:#64748B">ms</span>`;
      document.getElementById("qs-comp").textContent = `${qsRes.comps} comparisons | 3-Way Median-of-3`;
      document.getElementById("ts-time").innerHTML = `${nativeMs.toFixed(4)} <span style="font-size:14px;color:#64748B">ms</span>`;
      document.getElementById("dp-formula-box").innerHTML = `Active Discretization: <strong>${(1 / dpRes.scale).toFixed(1)} kg grid</strong> &nbsp;|&nbsp; Recurrence: <code>DP[i][w] = max(DP[i-1][w], DP[i-1][w - w_i] + v_i)</code>`;
      renderParcelTable("selected-table-wrap", dpRes.selected, ["id", "destination_id", "priority", "deadline_hours", "weight", "volume", "value", "composite_score"]);
      renderParcelTable("deferred-table-wrap", dpRes.unselected, ["id", "destination_id", "priority", "deadline_hours", "weight", "volume", "composite_score"]);
      renderDpTable(dpRes);

      const gap = Math.round(((fracBound - dpRes.totalValue) / Math.max(fracBound, 1e-6)) * 10000) / 100;
      document.getElementById("optimality-compare").innerHTML = `
        <strong>Theoretical Optimality Comparison:</strong><br/>
        &bull; <strong>0/1 Knapsack DP Value (Exact Integer Solution):</strong> ${dpRes.totalValue.toFixed(2)}<br/>
        &bull; <strong>Fractional Knapsack Upper Bound (Continuous Relaxation):</strong> ${fracBound.toFixed(2)}<br/>
        &bull; <strong>Optimality Gap (Indivisibility / Volume Penalty):</strong> ${gap}%
      `;

      // Tab 3
      drawRouteMap(routeRes, dpRes.selected);
      document.getElementById("route-summary-box").innerHTML = `
        <div><strong>Final Route Sequence:</strong><br/><code>${escapeHtml(routeRes.tour.join(" -> "))}</code></div>
        <div style="margin-top:6px;"><strong>Nearest Neighbor Distance:</strong> <code>${routeRes.nnDist.toFixed(2)} km</code></div>
        <div><strong>2-Opt Refined Distance:</strong> <code>${routeRes.finalDist.toFixed(2)} km</code></div>
        <div><strong>Distance Saved by 2-Opt:</strong> <code>${routeRes.saved.toFixed(2)} km</code> (${routeRes.pct}% improvement)</div>
        <div><strong>2-Opt Iterations:</strong> <code>${routeRes.iters}</code> passes &bull; <strong>Routing Time:</strong> <code>${routeRes.ms.toFixed(3)} ms</code></div>
      `;
      const legsWrap = document.getElementById("legs-table-wrap");
      if (routeRes.legs.length) {
        let lHtml = `<table><thead><tr><th>Leg</th><th>From</th><th>To</th><th>Dist (km)</th><th>Road Path</th><th>Pkgs</th></tr></thead><tbody>`;
        for (const l of routeRes.legs) {
          lHtml += `<tr><td>${l.leg}</td><td>${escapeHtml(l.from)}</td><td>${escapeHtml(l.to)}</td><td>${l.distKm.toFixed(2)}</td><td><code>${escapeHtml(l.roadPath.join(" -> "))}</code></td><td>${l.deliveredCount}</td></tr>`;
        }
        lHtml += `</tbody></table>`;
        legsWrap.innerHTML = lHtml;
      } else {
        legsWrap.innerHTML = `<div style="padding:14px; font-size:13px; color:#64748B;">No active delivery legs for current packing selection.</div>`;
      }

      // Tab 5 Manifest
      const estMins = Math.round(((routeRes.finalDist / 35.0) * 60.0 + dpRes.selected.length * 4.0) * 10) / 10;
      document.getElementById("manifest-box").innerHTML = `
        <div style="font-size:15.5px; font-weight:700; margin-bottom:8px; font-family:'Merriweather',serif; color:#1B365D;">DAKIYAOS DISPATCH MANIFEST &mdash; TRIP ORDER #2026-DAA-01</div>
        <div><strong>Origin Hub:</strong> ${escapeHtml(routeRes.depotId)} (${escapeHtml(depotNode ? depotNode.name : "N/A")})</div>
        <div><strong>Assigned Vehicle:</strong> Standard Delivery Van #4</div>
        <div><strong>Payload Weight:</strong> ${dpRes.totalWeight.toFixed(2)} kg / ${weightCap.toFixed(1)} kg (${utilPct}% capacity)</div>
        <div><strong>Payload Volume:</strong> ${dpRes.totalVolume.toFixed(2)} L / ${volumeCap.toFixed(1)} L (${volPct}% capacity)</div>
        <div><strong>Total Route Distance:</strong> ${routeRes.finalDist.toFixed(2)} km</div>
        <div><strong>Estimated Route Duration:</strong> ${estMins} minutes</div>
        <div><strong>Dispatch Route Sequence:</strong> ${escapeHtml(routeRes.tour.join(" -> "))}</div>
        <div><strong>Loaded Parcels:</strong> ${dpRes.selected.length} item(s)</div>
      `;
      renderParcelTable("manifest-table-wrap", dpRes.selected, ["id", "destination_id", "priority", "deadline_hours", "weight", "volume", "composite_score", "description"]);

      lastReport = {
        brand: "DakiyaOS",
        total_parcels_evaluated: parcels.length,
        parcels_selected_for_trip: dpRes.selected.length,
        parcels_deferred: dpRes.unselected.length,
        total_cargo_weight_kg: dpRes.totalWeight,
        weight_capacity_kg: weightCap,
        weight_utilization_pct: utilPct,
        total_cargo_volume_l: dpRes.totalVolume,
        volume_capacity_l: volumeCap,
        volume_utilization_pct: volPct,
        total_trip_utility_value: dpRes.totalValue,
        fractional_upper_bound: fracBound,
        tour_sequence: routeRes.tour,
        total_route_distance_km: routeRes.finalDist,
        estimated_driving_mins: estMins,
        runtimes_ms: { sorting: msRes.ms, knapsack_dp: dpRes.ms, tsp_routing: routeRes.ms, total_pipeline: totalMs }
      };
    }

    function parseCsv(text) {
      const lines = text.trim().split(/\\r?\\n/).filter(l => l.trim());
      if (lines.length < 2) return [];
      const splitRow = (line) => {
        const res = [];
        let cur = "", inQ = false;
        for (let i = 0; i < line.length; i++) {
          const ch = line[i];
          if (ch === '"') inQ = !inQ;
          else if (ch === ',' && !inQ) { res.push(cur.trim()); cur = ""; }
          else cur += ch;
        }
        res.push(cur.trim());
        return res;
      };
      const headers = splitRow(lines[0]).map(h => h.toLowerCase());
      const out = [];
      for (let i = 1; i < lines.length; i++) {
        const vals = splitRow(lines[i]);
        const row = {};
        headers.forEach((h, idx) => { row[h] = vals[idx] ?? ""; });
        if (!row.destination_id) continue;
        out.push({
          id: row.id || `PKG-${i}`,
          destination_id: row.destination_id,
          priority: row.priority || "Medium",
          deadline_hours: parseFloat(row.deadline_hours) || 4.0,
          weight: parseFloat(row.weight) || 2.0,
          volume: parseFloat(row.volume) || 5.0,
          value: parseFloat(row.value) || 25.0,
          description: row.description || "Uploaded Item"
        });
      }
      return out;
    }

    // Event Wiring
    document.getElementById("scenario-select").addEventListener("change", (e) => {
      const val = e.target.value;
      document.getElementById("csv-panel").style.display = val === "csv" ? "flex" : "none";
      const defaults = { small: [15, 50], medium: [40, 120], large: [80, 250], csv: [30, 100] }[val];
      document.getElementById("weight-cap").value = defaults[0];
      document.getElementById("volume-cap").value = defaults[1];
      updateDashboard();
    });

    ["weight-cap", "volume-cap", "sort-select", "value-mode", "use-2opt"].forEach(id => {
      document.getElementById(id).addEventListener("input", updateDashboard);
      document.getElementById(id).addEventListener("change", updateDashboard);
    });

    document.getElementById("csv-input").addEventListener("change", (e) => {
      const file = e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = () => {
        const parsed = parseCsv(reader.result);
        if (parsed.length) {
          customParcels = parsed;
          document.getElementById("csv-status").textContent = `Loaded ${parsed.length} parcels onto Metro network.`;
          document.getElementById("csv-status").style.color = "#1E4D2B";
        } else {
          document.getElementById("csv-status").textContent = "No valid rows found in CSV.";
          document.getElementById("csv-status").style.color = "#8B1E1E";
        }
        updateDashboard();
      };
      reader.readAsText(file);
    });

    document.getElementById("download-sample-csv").addEventListener("click", () => {
      const blob = new Blob([SAMPLE_CSV], { type: "text/csv" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "dakiyaos_parcels_sample.csv";
      a.click();
    });

    document.getElementById("download-json-btn").addEventListener("click", () => {
      if (!lastReport) return;
      const blob = new Blob([JSON.stringify(lastReport, null, 2)], { type: "application/json" });
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "dakiyaos_dispatch_manifest.json";
      a.click();
    });

    document.querySelectorAll(".tab-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.tab).classList.add("active");
        if (btn.dataset.tab === "t4") renderAllCharts();
      });
    });

    document.getElementById("nav-courier").addEventListener("click", () => {
      document.getElementById("nav-courier").classList.add("active");
      document.getElementById("nav-developer").classList.remove("active");
      document.getElementById("view-courier").style.display = "block";
      document.getElementById("view-developer").style.display = "none";
      document.getElementById("sidebar").classList.remove("hidden");
    });

    document.getElementById("nav-developer").addEventListener("click", () => {
      document.getElementById("nav-developer").classList.add("active");
      document.getElementById("nav-courier").classList.remove("active");
      document.getElementById("view-courier").style.display = "none";
      document.getElementById("view-developer").style.display = "block";
      document.getElementById("sidebar").classList.add("hidden");
    });

    document.getElementById("toggle-sidebar").addEventListener("click", () => {
      document.getElementById("sidebar").classList.toggle("collapsed-mobile");
    });

    // Boot cleanly
    updateDashboard();
    renderAllCharts();
  </script>
</body>
</html>
"""

html_output = (
    HTML_TEMPLATE
    .replace("__FAVICON_B64__", favicon_b64)
    .replace("__BANNER_B64__", banner_b64)
    .replace("__LOGO_B64__", logo_b64)
    .replace("__DEV_B64__", dev_b64)
    .replace("__DATASETS_JSON__", json.dumps(datasets))
    .replace("__BENCHMARKS_JSON__", json.dumps(benchmarks))
    .replace("__SAMPLE_CSV_JSON__", json.dumps(sample_csv))
)

with open(os.path.join(PROJECT_ROOT, "index.html"), "w", encoding="utf-8") as f:
    f.write(html_output)

vercel_config = {
    "version": 2,
    "builds": [
        {"src": "index.html", "use": "@vercel/static"},
        {"src": "assets/**", "use": "@vercel/static"},
        {"src": "output/*.png", "use": "@vercel/static"},
        {"src": "data/parcels_sample.csv", "use": "@vercel/static"}
    ],
    "routes": [
        {"src": "/assets/(.*)", "dest": "/assets/$1"},
        {"src": "/output/(.*)", "dest": "/output/$1"},
        {"src": "/(.*)", "dest": "/index.html"}
    ]
}

with open(os.path.join(PROJECT_ROOT, "vercel.json"), "w", encoding="utf-8") as f:
    json.dump(vercel_config, f, indent=2)

print(f"Generated fast static DakiyaOS index.html ({os.path.getsize(os.path.join(PROJECT_ROOT, 'index.html')) / 1024:.1f} KB) and vercel.json")
