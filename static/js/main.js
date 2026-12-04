/* ============================================================
   FraudGuard AI — Main JS
   ============================================================ */

const API_BASE = "";   // same-origin Flask

// ── On Load ───────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  loadStats();
  renderDashboardCharts();
  // Set today as default reading date
  const today = new Date().toISOString().split("T")[0];
  document.getElementById("reading_date").value = today;
});

// ── Stats ──────────────────────────────────────────────────────
async function loadStats() {
  try {
    const res = await fetch(`${API_BASE}/api/stats`);
    const d = await res.json();
    document.getElementById("stat-total").textContent    = d.total_cases_analyzed.toLocaleString();
    document.getElementById("stat-fraud").textContent    = d.fraud_cases_detected.toLocaleString();
    document.getElementById("stat-saved").textContent    = `₹${d.amount_saved_lakhs}L`;
    document.getElementById("stat-accuracy").textContent = `${d.detection_accuracy}%`;
    document.getElementById("stat-pending").textContent  = d.pending_investigations;
    document.getElementById("stat-monthly").textContent  = d.cases_this_month;
  } catch (e) {
    console.warn("Stats not loaded:", e);
  }
}

// ── Tab Switching ─────────────────────────────────────────────
function switchTab(name) {
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
  document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
  document.getElementById(`tab-${name}`).classList.add("active");
  event.target.classList.add("active");
}

// ── Form Analysis ─────────────────────────────────────────────
async function analyzeForm(e) {
  e.preventDefault();
  const payload = collectFormData();
  if (!payload.customer_id || !payload.current_units || !payload.previous_units) {
    alert("Please fill in the required fields: Customer ID, Current Units, Previous Units.");
    return;
  }
  showLoader();
  try {
    const res = await fetch(`${API_BASE}/api/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await res.json();
    hideLoader();
    renderResult(data);
  } catch (err) {
    hideLoader();
    alert("Error connecting to the AI backend. Make sure Flask is running on port 5000.");
    console.error(err);
  }
}

function collectFormData() {
  return {
    customer_id:          val("customer_id"),
    account_number:       val("account_number"),
    location:             val("location"),
    consumer_type:        val("consumer_type"),
    current_units:        numVal("current_units"),
    previous_units:       numVal("previous_units"),
    avg_units:            numVal("avg_units") || numVal("previous_units"),
    current_bill:         numVal("current_bill"),
    previous_bill:        numVal("previous_bill"),
    reading_date:         val("reading_date"),
    meter_serial:         val("meter_serial"),
    power_factor:         parseFloat(val("power_factor")) || 0.95,
    meter_status:         val("meter_status"),
    last_inspection:      val("last_inspection"),
    peak_usage:           numVal("peak_usage") || 60,
    off_peak_usage:       numVal("off_peak_usage") || 40,
    zero_reading_months:  numVal("zero_reading_months") || 0,
    disputes:             numVal("disputes") || 0
  };
}

function val(id) { return document.getElementById(id)?.value?.trim() || ""; }
function numVal(id) { return parseFloat(document.getElementById(id)?.value) || 0; }

// ── Render Result ─────────────────────────────────────────────
function renderResult(data) {
  const panel = document.getElementById("resultPanel");
  const header = document.getElementById("resultHeader");
  const body = document.getElementById("resultBody");

  const score = data.fraud_risk_score || 0;
  const level = data.fraud_risk_level || "LOW";
  const detected = data.fraud_detected ? "⚠️ FRAUD DETECTED" : "✅ No Fraud Detected";
  const scoreColor = level === "LOW" ? "var(--accent-green)"
                   : level === "MEDIUM" ? "var(--accent-yellow)"
                   : "var(--accent)";

  header.innerHTML = `
    <div>
      <div style="font-size:11px; color:var(--text-muted); margin-bottom:6px; text-transform:uppercase; letter-spacing:.8px;">
        Analysis Result · ${data.customer_id || ""}
      </div>
      <div style="display:flex; align-items:center; gap:12px; flex-wrap:wrap;">
        <span class="risk-badge risk-${level}">${riskIcon(level)} ${level} RISK</span>
        <span style="font-size:14px; font-weight:600; color:${data.fraud_detected ? 'var(--accent)' : 'var(--accent-green)'}">
          ${detected}
        </span>
        <span style="font-size:12px; color:var(--text-muted);">
          Source: ${data.source || "AI"} · ${data.analyzed_at ? new Date(data.analyzed_at).toLocaleTimeString() : ""}
        </span>
      </div>
    </div>
    <div class="score-circle" style="border-color:${scoreColor}; color:${scoreColor};">
      <span class="score-num">${score}</span>
      <span class="score-label">/ 100</span>
    </div>`;

  // Build risk progress bar
  const barClass = score >= 50 ? "danger" : "";
  const indicators = (data.key_indicators || []).map(i => `<li>⚠️ ${i}</li>`).join("");
  const actions = (data.recommended_actions || []).map(a => `<li>✅ ${a}</li>`).join("");
  const fraudTypes = (data.fraud_types || []).map(t =>
    `<span class="fraud-tag ${t === 'None Detected' ? 'safe' : ''}">${t}</span>`
  ).join("");

  body.innerHTML = `
    <div>
      <div class="result-section-title">Risk Score Progress</div>
      <div class="progress-bar-wrapper">
        <div class="progress-bar ${barClass}" style="width:${score}%;"></div>
      </div>
      <div style="display:flex; justify-content:space-between; font-size:12px; margin-top:4px; color:var(--text-muted);">
        <span>0 — Safe</span><span>50 — Medium</span><span>100 — Critical</span>
      </div>
    </div>

    <div>
      <div class="result-section-title">Fraud Types Identified</div>
      <div class="fraud-types">${fraudTypes || '<span class="fraud-tag safe">None Detected</span>'}</div>
    </div>

    <div>
      <div class="result-section-title">Key Anomaly Indicators</div>
      <ul class="indicators-list">${indicators || "<li>No significant anomalies detected.</li>"}</ul>
    </div>

    <div>
      <div class="result-section-title">AI Explanation</div>
      <div class="explanation-box">${data.explanation || "No explanation available."}</div>
    </div>

    <div>
      <div class="result-section-title">Recommended Actions</div>
      <ul class="actions-list">${actions || "<li>Continue routine monitoring.</li>"}</ul>
    </div>

    <div style="display:flex; gap:12px; flex-wrap:wrap; margin-top:8px;">
      <span style="font-size:13px; color:var(--text-muted);">
        Confidence: <strong style="color:var(--text-primary);">${data.confidence_level || "—"}</strong>
      </span>
      <span style="font-size:13px; color:var(--text-muted);">
        Status: <strong style="color:var(--accent-blue);">${data.status || "—"}</strong>
      </span>
    </div>`;

  panel.classList.add("visible");
  panel.scrollIntoView({ behavior: "smooth", block: "start" });
}

function riskIcon(level) {
  return { LOW: "🟢", MEDIUM: "🟡", HIGH: "🔴", CRITICAL: "🚨" }[level] || "⚪";
}

// ── Sample Data Loader ─────────────────────────────────────────
async function loadSampleData() {
  try {
    const res = await fetch(`${API_BASE}/api/sample-data`);
    const d = await res.json();
    const s = d.samples[Math.floor(Math.random() * d.samples.length)];
    setVal("customer_id", s.customer_id);
    setVal("account_number", s.account_number);
    setVal("location", s.location);
    setVal("consumer_type", s.consumer_type);
    setVal("current_units", s.current_units);
    setVal("previous_units", s.previous_units);
    setVal("avg_units", s.avg_units);
    setVal("current_bill", s.current_bill);
    setVal("previous_bill", s.previous_bill);
    setVal("reading_date", s.reading_date);
    setVal("meter_serial", s.meter_serial);
    setVal("power_factor", s.power_factor);
    setVal("meter_status", s.meter_status);
    setVal("last_inspection", s.last_inspection);
    setVal("peak_usage", s.peak_usage);
    setVal("off_peak_usage", s.off_peak_usage);
    setVal("zero_reading_months", s.zero_reading_months);
    setVal("disputes", s.disputes);

    // Switch to analyzer tab
    document.querySelectorAll(".tab-btn")[0].click();
    document.getElementById("resultPanel").classList.remove("visible");
  } catch (e) {
    alert("Could not load sample data. Ensure Flask is running.");
  }
}

function setVal(id, val) {
  const el = document.getElementById(id);
  if (el) el.value = val;
}

// ── Clear Form ────────────────────────────────────────────────
function clearForm() {
  document.getElementById("analyzeForm").reset();
  document.getElementById("resultPanel").classList.remove("visible");
}

// ── Batch Analysis ────────────────────────────────────────────
async function runBatchAnalysis() {
  showLoader();
  try {
    const sampleRes = await fetch(`${API_BASE}/api/sample-data`);
    const sampleData = await sampleRes.json();

    const res = await fetch(`${API_BASE}/api/batch-analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bills: sampleData.samples })
    });
    const data = await res.json();
    hideLoader();
    renderBatchResults(data);
  } catch (e) {
    hideLoader();
    alert("Batch analysis failed. Ensure Flask backend is running.");
  }
}

function renderBatchResults(data) {
  const wrapper = document.getElementById("batchResultWrapper");
  const tbody = document.getElementById("batchTableBody");
  const summary = document.getElementById("batchSummary");
  const s = data.summary || {};

  tbody.innerHTML = data.results.map(r => {
    const scoreColor = r.fraud_risk_level === "LOW" ? "var(--accent-green)"
                     : r.fraud_risk_level === "MEDIUM" ? "var(--accent-yellow)"
                     : "var(--accent)";
    return `<tr>
      <td><strong>${r.customer_id}</strong></td>
      <td><span class="table-badge" style="background:rgba(9,132,227,0.1);color:#74b9ff;border:1px solid rgba(9,132,227,0.2);">${r.consumer_type || "—"}</span></td>
      <td>${r.current_units || "—"} kWh</td>
      <td><strong style="color:${scoreColor}">${r.fraud_risk_score}/100</strong></td>
      <td><span class="risk-badge risk-${r.fraud_risk_level}" style="font-size:11px;padding:4px 10px;">${riskIcon(r.fraud_risk_level)} ${r.fraud_risk_level}</span></td>
      <td>${r.fraud_detected ? '<span style="color:var(--accent);font-weight:700;">⚠️ YES</span>' : '<span style="color:var(--accent-green);font-weight:700;">✅ NO</span>'}</td>
      <td><span style="color:var(--text-secondary)">${r.confidence_level || "—"}</span></td>
    </tr>`;
  }).join("");

  document.getElementById("bs-total").textContent = s.total_analyzed || "—";
  document.getElementById("bs-fraud").textContent = s.fraud_detected_count || "0";
  document.getElementById("bs-high").textContent  = s.high_risk_count || "0";
  document.getElementById("bs-avg").textContent   = s.average_risk_score || "—";

  wrapper.style.display = "block";
  summary.style.display = "block";
}

// ── Dashboard SVG Charts ──────────────────────────────────────
function renderDashboardCharts() {
  renderBarChart("fraudTypeChart", [
    { label: "Meter Tampering", value: 38, color: "#e94560" },
    { label: "Load Diversion",  value: 27, color: "#fdcb6e" },
    { label: "Meter Bypass",    value: 20, color: "#0984e3" },
    { label: "Abnormal Consump.", value: 10, color: "#a29bfe" },
    { label: "Other",           value: 5,  color: "#55efc4" }
  ]);

  renderDonutChart("riskChart", [
    { label: "LOW",      value: 61, color: "#00b894" },
    { label: "MEDIUM",   value: 21, color: "#fdcb6e" },
    { label: "HIGH",     value: 12, color: "#e94560" },
    { label: "CRITICAL", value: 6,  color: "#ff7675" }
  ]);
}

function renderBarChart(containerId, data) {
  const container = document.getElementById(containerId);
  if (!container) return;
  const max = Math.max(...data.map(d => d.value));
  container.innerHTML = data.map(d => `
    <div style="display:flex; align-items:center; gap:10px; margin-bottom:14px;">
      <div style="width:120px; font-size:12px; color:var(--text-secondary); text-align:right; flex-shrink:0;">${d.label}</div>
      <div style="flex:1; background:rgba(255,255,255,0.05); border-radius:4px; overflow:hidden; height:20px;">
        <div style="width:${(d.value/max)*100}%; height:100%; background:${d.color}; border-radius:4px;
                    display:flex; align-items:center; padding-left:8px;">
          <span style="font-size:11px; font-weight:700; color:#fff;">${d.value}%</span>
        </div>
      </div>
    </div>`).join("");
}

function renderDonutChart(containerId, data) {
  const container = document.getElementById(containerId);
  if (!container) return;
  const size = 200, cx = 100, cy = 100, r = 70, ir = 42;
  const total = data.reduce((s, d) => s + d.value, 0);
  let angle = -Math.PI / 2;
  let paths = "";
  data.forEach(d => {
    const slice = (d.value / total) * 2 * Math.PI;
    const x1 = cx + r * Math.cos(angle), y1 = cy + r * Math.sin(angle);
    const x2 = cx + r * Math.cos(angle + slice), y2 = cy + r * Math.sin(angle + slice);
    const ix1 = cx + ir * Math.cos(angle), iy1 = cy + ir * Math.sin(angle);
    const ix2 = cx + ir * Math.cos(angle + slice), iy2 = cy + ir * Math.sin(angle + slice);
    const large = slice > Math.PI ? 1 : 0;
    paths += `<path d="M${ix1},${iy1} L${x1},${y1} A${r},${r} 0 ${large},1 ${x2},${y2} L${ix2},${iy2} A${ir},${ir} 0 ${large},0 ${ix1},${iy1}" fill="${d.color}" opacity="0.9"/>`;
    angle += slice;
  });
  const legend = data.map(d =>
    `<div style="display:flex;align-items:center;gap:6px;font-size:12px;color:var(--text-secondary);">
      <div style="width:10px;height:10px;border-radius:50%;background:${d.color};flex-shrink:0;"></div>
      <span>${d.label} (${d.value}%)</span>
    </div>`
  ).join("");
  container.innerHTML = `
    <div style="display:flex; align-items:center; gap:20px; flex-wrap:wrap;">
      <svg width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">${paths}</svg>
      <div style="display:flex; flex-direction:column; gap:8px;">${legend}</div>
    </div>`;
}

// ── Loader ─────────────────────────────────────────────────────
function showLoader() { document.getElementById("loaderOverlay").classList.add("active"); }
function hideLoader() { document.getElementById("loaderOverlay").classList.remove("active"); }
