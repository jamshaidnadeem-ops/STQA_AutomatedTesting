"""
SQTA Dashboard — Smart Automated Testing Framework
A beautiful Flask dashboard showing test results, stats, and failure details.
Run: python core/dashboard.py
Then visit: http://127.0.0.1:5000
"""
from flask import Flask, render_template_string
import json
import os

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>SQTA Dashboard — Groovy Pakistan</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet"/>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Inter', sans-serif;
      background: #0d1117;
      color: #e6edf3;
      min-height: 100vh;
    }

    /* ── HEADER ─────────────────────────────────── */
    header {
      background: linear-gradient(135deg, #161b22 0%, #0d1117 100%);
      border-bottom: 1px solid #30363d;
      padding: 24px 40px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    header .brand { display: flex; align-items: center; gap: 14px; }
    header .brand .logo {
      width: 44px; height: 44px;
      background: linear-gradient(135deg, #238636, #2ea043);
      border-radius: 10px;
      display: flex; align-items: center; justify-content: center;
      font-size: 22px;
    }
    header .brand h1 { font-size: 22px; font-weight: 700; color: #f0f6fc; }
    header .brand p { font-size: 12px; color: #7d8590; margin-top: 2px; }
    header .run-info { text-align: right; }
    header .run-info .run-time { font-size: 13px; color: #7d8590; }
    header .run-info .run-date { font-size: 11px; color: #484f58; margin-top: 3px; }

    /* ── LAYOUT ──────────────────────────────────── */
    .container { max-width: 1280px; margin: 0 auto; padding: 32px 40px; }

    /* ── OVERALL STATUS BANNER ───────────────────── */
    .status-banner {
      border-radius: 12px;
      padding: 20px 28px;
      margin-bottom: 32px;
      display: flex;
      align-items: center;
      gap: 16px;
      font-size: 16px;
      font-weight: 600;
    }
    .status-banner.all-pass {
      background: linear-gradient(135deg, #0d2818, #0f3320);
      border: 1px solid #238636;
      color: #3fb950;
    }
    .status-banner.has-fail {
      background: linear-gradient(135deg, #2d1117, #3d1c20);
      border: 1px solid #da3633;
      color: #f85149;
    }
    .status-banner .icon { font-size: 28px; }
    .status-banner .meta { font-weight: 400; font-size: 13px; color: #7d8590; margin-top: 2px; }

    /* ── STATS GRID ──────────────────────────────── */
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 16px;
      margin-bottom: 32px;
    }
    .stat-card {
      background: #161b22;
      border: 1px solid #30363d;
      border-radius: 12px;
      padding: 20px;
      transition: border-color 0.2s, transform 0.2s;
    }
    .stat-card:hover { border-color: #58a6ff; transform: translateY(-2px); }
    .stat-card .label { font-size: 11px; text-transform: uppercase; letter-spacing: 0.8px; color: #7d8590; font-weight: 600; }
    .stat-card .value { font-size: 36px; font-weight: 800; margin-top: 8px; line-height: 1; }
    .stat-card .sub { font-size: 11px; color: #484f58; margin-top: 6px; }
    .val-total { color: #58a6ff; }
    .val-pass  { color: #3fb950; }
    .val-fail  { color: #f85149; }
    .val-smoke { color: #d2a8ff; }
    .val-reg   { color: #ffa657; }

    /* ── SECTION TITLE ───────────────────────────── */
    .section-title {
      font-size: 14px;
      font-weight: 600;
      color: #7d8590;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      margin-bottom: 16px;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .section-title::after {
      content: '';
      flex: 1;
      height: 1px;
      background: #30363d;
    }

    /* ── MODULE CARDS ────────────────────────────── */
    .modules-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
      margin-bottom: 32px;
    }
    .module-card {
      background: #161b22;
      border: 1px solid #30363d;
      border-radius: 12px;
      padding: 20px;
      transition: border-color 0.2s;
    }
    .module-card:hover { border-color: #388bfd; }
    .module-card .mod-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 16px; }
    .module-card .mod-name { font-weight: 700; font-size: 15px; color: #f0f6fc; }
    .module-card .mod-badge {
      font-size: 10px; font-weight: 700; padding: 3px 8px;
      border-radius: 20px; text-transform: uppercase; letter-spacing: 0.5px;
    }
    .badge-pass { background: #0d2818; color: #3fb950; border: 1px solid #238636; }
    .badge-fail { background: #2d1117; color: #f85149; border: 1px solid #da3633; }
    .module-card .mod-progress-bar {
      height: 6px; background: #21262d; border-radius: 999px; overflow: hidden; margin-bottom: 12px;
    }
    .module-card .mod-progress-fill {
      height: 100%;
      border-radius: 999px;
      transition: width 0.5s ease;
    }
    .fill-pass { background: linear-gradient(90deg, #238636, #3fb950); }
    .fill-fail { background: linear-gradient(90deg, #da3633, #f85149); }
    .module-card .mod-tests { display: flex; justify-content: space-between; font-size: 12px; color: #7d8590; }
    .module-card .mod-duration { font-size: 11px; color: #484f58; margin-top: 6px; }

    /* ── RESULTS TABLE ───────────────────────────── */
    .table-wrap {
      background: #161b22;
      border: 1px solid #30363d;
      border-radius: 12px;
      overflow: hidden;
      margin-bottom: 32px;
    }
    table { width: 100%; border-collapse: collapse; }
    thead th {
      padding: 12px 16px;
      text-align: left;
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.7px;
      color: #7d8590;
      background: #0d1117;
      border-bottom: 1px solid #30363d;
    }
    tbody tr {
      border-bottom: 1px solid #21262d;
      transition: background 0.15s;
    }
    tbody tr:last-child { border-bottom: none; }
    tbody tr:hover { background: #1c2128; }
    tbody td { padding: 12px 16px; font-size: 13px; vertical-align: middle; }
    .td-name { font-family: 'Courier New', monospace; font-size: 12px; color: #79c0ff; font-weight: 500; }
    .td-module { color: #7d8590; font-size: 12px; }
    .td-time { color: #7d8590; font-size: 12px; white-space: nowrap; }
    .td-duration { color: #7d8590; font-size: 12px; }

    /* ── PILLS ───────────────────────────────────── */
    .pill {
      display: inline-block;
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }
    .pill-pass    { background: #0d2818; color: #3fb950; border: 1px solid #238636; }
    .pill-fail    { background: #2d1117; color: #f85149; border: 1px solid #da3633; }
    .pill-smoke   { background: #1a1040; color: #d2a8ff; border: 1px solid #8957e5; }
    .pill-reg     { background: #1e1505; color: #ffa657; border: 1px solid #bd561d; }
    .pill-timeout { background: #2b2007; color: #e3b341; border: 1px solid #9e6a03; }
    .pill-locator { background: #2d1117; color: #f85149; border: 1px solid #da3633; }
    .pill-unknown { background: #21262d; color: #8b949e; border: 1px solid #30363d; }

    /* ── FAILURE DETAIL ──────────────────────────── */
    .failure-section { margin-bottom: 32px; }
    .failure-card {
      background: #160e0e;
      border: 1px solid #da3633;
      border-radius: 12px;
      padding: 20px;
      margin-bottom: 12px;
    }
    .failure-card .f-header { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
    .failure-card .f-test { font-family: monospace; font-size: 13px; color: #f85149; font-weight: 700; }
    .failure-card .f-error {
      background: #0d1117;
      border: 1px solid #30363d;
      border-radius: 8px;
      padding: 12px 16px;
      font-family: monospace;
      font-size: 11px;
      color: #8b949e;
      white-space: pre-wrap;
      word-break: break-all;
    }

    /* ── EMPTY STATE ─────────────────────────────── */
    .empty {
      text-align: center;
      padding: 60px 20px;
      color: #484f58;
    }
    .empty .e-icon { font-size: 48px; margin-bottom: 16px; }
    .empty h3 { font-size: 18px; color: #7d8590; margin-bottom: 8px; }
    .empty p { font-size: 13px; }

    /* ── FOOTER ──────────────────────────────────── */
    footer {
      border-top: 1px solid #21262d;
      padding: 20px 40px;
      text-align: center;
      font-size: 11px;
      color: #484f58;
    }
  </style>
</head>
<body>

<header>
  <div class="brand">
    <div class="logo">🤖</div>
    <div>
      <h1>SQTA Dashboard</h1>
      <p>Smart Automated Testing Framework — Groovy Pakistan</p>
    </div>
  </div>
  <div class="run-info">
    <div class="run-time">⏱ Last run: {{ last_run }}</div>
    <div class="run-date">📄 Report: reports/test_results.json</div>
  </div>
</header>

<div class="container">

  {# ── STATUS BANNER ─────────────────────────── #}
  {% if total > 0 %}
    {% if failed == 0 %}
    <div class="status-banner all-pass">
      <span class="icon">✅</span>
      <div>
        <div>All {{ total }} tests passed successfully!</div>
        <div class="meta">No failures detected · Self-healing locators active · SQTA v1.0</div>
      </div>
    </div>
    {% else %}
    <div class="status-banner has-fail">
      <span class="icon">❌</span>
      <div>
        <div>{{ failed }} test{{ 's' if failed > 1 else '' }} failed out of {{ total }}</div>
        <div class="meta">Failure analysis complete · Check details below</div>
      </div>
    </div>
    {% endif %}
  {% endif %}

  {# ── STATS GRID ────────────────────────────── #}
  <div class="stats-grid">
    <div class="stat-card">
      <div class="label">Total Tests</div>
      <div class="value val-total">{{ total }}</div>
      <div class="sub">across {{ modules|length }} modules</div>
    </div>
    <div class="stat-card">
      <div class="label">Passed</div>
      <div class="value val-pass">{{ passed }}</div>
      <div class="sub">{{ pass_rate }}% pass rate</div>
    </div>
    <div class="stat-card">
      <div class="label">Failed</div>
      <div class="value val-fail">{{ failed }}</div>
      <div class="sub">{{ fail_rate }}% failure rate</div>
    </div>
    <div class="stat-card">
      <div class="label">Smoke Tests</div>
      <div class="value val-smoke">{{ smoke_count }}</div>
      <div class="sub">critical path coverage</div>
    </div>
    <div class="stat-card">
      <div class="label">Total Duration</div>
      <div class="value val-reg" style="font-size:28px;">{{ total_duration }}s</div>
      <div class="sub">end-to-end runtime</div>
    </div>
  </div>

  {# ── MODULE BREAKDOWN ──────────────────────── #}
  <div class="section-title">📦 Module Breakdown</div>
  {% if modules %}
  <div class="modules-grid">
    {% for mod_name, mod_data in modules.items() %}
    <div class="module-card">
      <div class="mod-header">
        <div class="mod-name">{{ mod_name }}</div>
        {% if mod_data.failed == 0 %}
        <span class="mod-badge badge-pass">✓ Pass</span>
        {% else %}
        <span class="mod-badge badge-fail">✗ Fail</span>
        {% endif %}
      </div>
      <div class="mod-progress-bar">
        <div class="mod-progress-fill {{ 'fill-pass' if mod_data.failed == 0 else 'fill-fail' }}"
             style="width: {{ mod_data.pass_rate }}%"></div>
      </div>
      <div class="mod-tests">
        <span>{{ mod_data.passed }} passed</span>
        <span>{{ mod_data.failed }} failed</span>
        <span>{{ mod_data.total }} total</span>
      </div>
      <div class="mod-duration">⏱ {{ mod_data.duration }}s total</div>
    </div>
    {% endfor %}
  </div>
  {% endif %}

  {# ── ALL RESULTS TABLE ─────────────────────── #}
  <div class="section-title">📋 All Test Results</div>
  {% if results %}
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>Status</th>
          <th>Test Name</th>
          <th>Module</th>
          <th>Type</th>
          <th>Duration</th>
          <th>Timestamp</th>
        </tr>
      </thead>
      <tbody>
        {% for r in results %}
        <tr>
          <td>
            {% if r.status == 'PASSED' %}
            <span class="pill pill-pass">✓ Pass</span>
            {% else %}
            <span class="pill pill-fail">✗ Fail</span>
            {% endif %}
          </td>
          <td class="td-name">{{ r.test_name }}</td>
          <td class="td-module">{{ r.module }}</td>
          <td>
            {% if r.marker == 'smoke' %}
            <span class="pill pill-smoke">smoke</span>
            {% elif r.marker == 'regression' %}
            <span class="pill pill-reg">regression</span>
            {% else %}
            <span class="pill pill-unknown">general</span>
            {% endif %}
          </td>
          <td class="td-duration">{{ r.duration }}s</td>
          <td class="td-time">{{ r.timestamp }}</td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  </div>
  {% else %}
  <div class="empty">
    <div class="e-icon">📭</div>
    <h3>No test results yet</h3>
    <p>Run <code>python -m pytest --html=reports/report.html</code> first, then refresh this page.</p>
  </div>
  {% endif %}

  {# ── FAILURE DETAILS ───────────────────────── #}
  {% if failures %}
  <div class="failure-section">
    <div class="section-title">🔍 Failure Analysis</div>
    {% for f in failures %}
    <div class="failure-card">
      <div class="f-header">
        <span class="pill pill-fail">FAILED</span>
        <span class="f-test">{{ f.test_name }}</span>
        <span class="pill pill-{{ f.failure_category.lower() if f.failure_category else 'unknown' }}">
          {{ f.failure_category or 'UNKNOWN' }}
        </span>
        <span style="font-size:11px;color:#484f58;margin-left:auto;">{{ f.timestamp }}</span>
      </div>
      {% if f.error %}
      <div class="f-error">{{ f.error }}</div>
      {% endif %}
    </div>
    {% endfor %}
  </div>
  {% endif %}

</div>

<footer>
  SQTA Framework · Smart Automated Testing · Groovy Pakistan · Built with Selenium + Python + Flask
</footer>

</body>
</html>
"""


def load_results():
    """Load test results from the JSON log."""
    path = "reports/test_results.json"
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        try:
            return json.load(f)
        except Exception:
            return []


def compute_stats(results):
    """Compute all dashboard statistics from raw results."""
    total = len(results)
    passed = sum(1 for r in results if r.get("status") == "PASSED")
    failed = total - passed
    pass_rate = round((passed / total * 100) if total > 0 else 0)
    fail_rate = 100 - pass_rate
    smoke_count = sum(1 for r in results if r.get("marker") == "smoke")
    total_duration = round(sum(r.get("duration", 0) for r in results), 1)
    last_run = results[-1]["timestamp"] if results else "No runs yet"
    failures = [r for r in results if r.get("status") == "FAILED"]

    # Module breakdown
    modules = {}
    for r in results:
        mod = r.get("module", "Unknown")
        if mod not in modules:
            modules[mod] = {"total": 0, "passed": 0, "failed": 0, "duration": 0}
        modules[mod]["total"] += 1
        modules[mod]["duration"] = round(modules[mod]["duration"] + r.get("duration", 0), 1)
        if r.get("status") == "PASSED":
            modules[mod]["passed"] += 1
        else:
            modules[mod]["failed"] += 1
    for mod in modules:
        t = modules[mod]["total"]
        modules[mod]["pass_rate"] = round(modules[mod]["passed"] / t * 100) if t > 0 else 0

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "pass_rate": pass_rate,
        "fail_rate": fail_rate,
        "smoke_count": smoke_count,
        "total_duration": total_duration,
        "last_run": last_run,
        "failures": failures,
        "modules": modules,
    }


@app.route("/")
def index():
    results = load_results()
    stats = compute_stats(results)
    return render_template_string(
        HTML_TEMPLATE,
        results=results,
        **stats,
    )


if __name__ == "__main__":
    print("\n🚀 SQTA Dashboard running at: http://127.0.0.1:5000")
    print("   Make sure you've run the tests first so there is data to display.\n")
    app.run(debug=True, port=5000)
