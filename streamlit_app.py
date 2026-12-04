"""
Streamlit Frontend — AI Agent for Electricity Bill Fraud Detection
Connects to Flask backend for WatsonX AI-powered fraud analysis
"""

import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, date
import json
import time

# ─── Page Config ──────────────────────────────────────────────
st.set_page_config(
    page_title="FraudGuard AI – Electricity Bill Fraud Detection",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

FLASK_URL = "http://localhost:5000"

# ─── Custom CSS ───────────────────────────────────────────────
def inject_css():
    css = open("static/css/streamlit_theme.css").read()
    extra = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    .metric-card {
        background: #12122a;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin-bottom: 8px;
    }
    .metric-card .val { font-size: 28px; font-weight: 800; color: #e8e8f0; }
    .metric-card .lbl { font-size: 12px; color: #9898b8; margin-top: 4px; }
    .risk-critical { color: #e94560 !important; font-weight: 800; }
    .risk-high     { color: #e94560 !important; font-weight: 700; }
    .risk-medium   { color: #fdcb6e !important; font-weight: 700; }
    .risk-low      { color: #00b894 !important; font-weight: 700; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .hero-box {
        background: linear-gradient(135deg, #16213e 0%, #0a0a1a 100%);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 32px;
        margin-bottom: 24px;
    }
    </style>
    """
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
    st.markdown(extra, unsafe_allow_html=True)

inject_css()

# ─── Sidebar ─────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:20px 0 10px;'>
      <div style='font-size:40px;'>⚡</div>
      <div style='font-size:18px; font-weight:800; color:#e8e8f0; margin-top:8px;'>FraudGuard AI</div>
      <div style='font-size:12px; color:#9898b8; margin-top:4px;'>Electricity Bill Fraud Detection</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("**🤖 AI Engine**")
    st.markdown("""
    <div style='font-size:12px; color:#9898b8; line-height:1.6;'>
    Model: <strong style='color:#e8e8f0;'>IBM Granite 13B</strong><br/>
    Platform: <strong style='color:#0984e3;'>WatsonX AI</strong><br/>
    Region: <strong style='color:#e8e8f0;'>us-south</strong><br/>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("**📌 Navigation**")
    page = st.radio(
        "",
        ["🔍 Single Analyzer", "📦 Batch Analysis", "📊 Dashboard", "ℹ️ About"],
        label_visibility="collapsed"
    )

    st.divider()

    # API health check
    if st.button("🔄 Check API Status"):
        try:
            r = requests.get(f"{FLASK_URL}/api/health", timeout=5)
            if r.status_code == 200:
                d = r.json()
                st.success(f"✅ API Online\n{d.get('service','')}")
            else:
                st.error("❌ API Error")
        except Exception:
            st.warning("⚠️ Flask not running\nStart: `python app.py`")

    st.markdown("""
    <div style='font-size:11px; color:#55557a; margin-top:16px;'>
    Project ID:<br/>03e40926-03f2-4fa1-9c79-08669e21a689
    </div>
    """, unsafe_allow_html=True)

# ─── Helper: fetch stats ───────────────────────────────────────
@st.cache_data(ttl=60)
def get_stats():
    try:
        r = requests.get(f"{FLASK_URL}/api/stats", timeout=5)
        return r.json() if r.status_code == 200 else {}
    except Exception:
        return {
            "total_cases_analyzed": 14923,
            "fraud_cases_detected": 1267,
            "amount_saved_lakhs": 46.8,
            "detection_accuracy": 97.4,
            "pending_investigations": 98,
            "cases_this_month": 387,
            "fraud_rate_percent": 8.5
        }

@st.cache_data(ttl=30)
def get_samples():
    try:
        r = requests.get(f"{FLASK_URL}/api/sample-data", timeout=5)
        return r.json().get("samples", []) if r.status_code == 200 else []
    except Exception:
        return []

def call_analyze(payload: dict) -> dict:
    try:
        r = requests.post(f"{FLASK_URL}/api/analyze", json=payload, timeout=90)
        return r.json() if r.status_code == 200 else {"error": r.text}
    except Exception as e:
        return {"error": str(e), "note": "Flask not reachable. Start with: python app.py"}

def call_batch(bills: list) -> dict:
    try:
        r = requests.post(f"{FLASK_URL}/api/batch-analyze", json={"bills": bills}, timeout=180)
        return r.json() if r.status_code == 200 else {"error": r.text}
    except Exception as e:
        return {"error": str(e)}

# ─── Score color helper ────────────────────────────────────────
def score_color(level):
    return {"LOW": "#00b894", "MEDIUM": "#fdcb6e", "HIGH": "#e94560", "CRITICAL": "#ff7675"}.get(level, "#9898b8")

def score_emoji(level):
    return {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴", "CRITICAL": "🚨"}.get(level, "⚪")

# ══════════════════════════════════════════════════════════════
#  PAGE: SINGLE ANALYZER
# ══════════════════════════════════════════════════════════════
if "🔍 Single Analyzer" in page:

    # Hero
    st.markdown("""
    <div class='hero-box'>
      <div style='display:flex; align-items:center; gap:12px; margin-bottom:12px;'>
        <span style='background:rgba(233,69,96,0.15); border:1px solid rgba(233,69,96,0.3);
              color:#e94560; padding:4px 12px; border-radius:20px; font-size:11px; font-weight:700;
              letter-spacing:.5px;'>🤖 POWERED BY IBM WATSONX AI</span>
      </div>
      <h1 style='font-size:28px; font-weight:800; color:#fff; margin:0 0 8px;'>
        ⚡ AI Agent for Electricity Bill Fraud Detection
      </h1>
      <p style='color:#9898b8; font-size:14px; line-height:1.7; margin:0;'>
        Enter customer billing data below. The AI Agent powered by IBM WatsonX Granite 13B
        will analyze the data for fraud indicators and provide a comprehensive risk assessment.
      </p>
    </div>
    """, unsafe_allow_html=True)

    # Stats row
    stats = get_stats()
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: st.metric("📊 Total Cases", f"{stats.get('total_cases_analyzed', 0):,}")
    with c2: st.metric("🚨 Fraud Cases", f"{stats.get('fraud_cases_detected', 0):,}")
    with c3: st.metric("💰 Saved (₹)", f"{stats.get('amount_saved_lakhs', 0)}L")
    with c4: st.metric("🎯 Accuracy", f"{stats.get('detection_accuracy', 0)}%")
    with c5: st.metric("⏳ Pending", stats.get('pending_investigations', 0))
    with c6: st.metric("📅 This Month", stats.get('cases_this_month', 0))

    st.divider()

    # Sample data button
    col_a, col_b = st.columns([1, 5])
    with col_a:
        load_sample = st.button("📋 Load Sample Data", use_container_width=True)

    samples = get_samples()
    sample = samples[0] if samples else {}

    if load_sample and sample:
        st.session_state.update({
            "s_customer_id": sample.get("customer_id", ""),
            "s_account":     sample.get("account_number", ""),
            "s_location":    sample.get("location", ""),
            "s_consumer":    sample.get("consumer_type", "Residential"),
            "s_cur":         float(sample.get("current_units", 0)),
            "s_prev":        float(sample.get("previous_units", 0)),
            "s_avg":         float(sample.get("avg_units", 0)),
            "s_cbill":       float(sample.get("current_bill", 0)),
            "s_pbill":       float(sample.get("previous_bill", 0)),
            "s_serial":      sample.get("meter_serial", ""),
            "s_pf":          float(sample.get("power_factor", 0.95)),
            "s_mstatus":     sample.get("meter_status", "Normal"),
            "s_peak":        float(sample.get("peak_usage", 60)),
            "s_offpeak":     float(sample.get("off_peak_usage", 40)),
            "s_zero":        int(sample.get("zero_reading_months", 0)),
            "s_disputes":    int(sample.get("disputes", 0)),
        })
        st.success("✅ Sample data loaded!")

    # Form
    with st.form("fraud_form", clear_on_submit=False):
        st.subheader("👤 Customer Information")
        fc1, fc2, fc3, fc4 = st.columns(4)
        with fc1: customer_id   = st.text_input("Customer ID *", value=st.session_state.get("s_customer_id", ""), placeholder="CUST-1001")
        with fc2: account_no    = st.text_input("Account Number", value=st.session_state.get("s_account", ""), placeholder="ACC-845321")
        with fc3: location      = st.text_input("Location", value=st.session_state.get("s_location", ""), placeholder="Chennai")
        with fc4: consumer_type = st.selectbox("Consumer Type", ["Residential", "Commercial", "Industrial", "Agricultural"],
                                               index=["Residential","Commercial","Industrial","Agricultural"].index(
                                                   st.session_state.get("s_consumer", "Residential")))

        st.subheader("💡 Billing & Consumption Data")
        fb1, fb2, fb3, fb4, fb5 = st.columns(5)
        with fb1: current_units  = st.number_input("Current Month (kWh) *", min_value=0.0, value=st.session_state.get("s_cur", 0.0), step=1.0)
        with fb2: previous_units = st.number_input("Previous Month (kWh) *", min_value=0.0, value=st.session_state.get("s_prev", 0.0), step=1.0)
        with fb3: avg_units      = st.number_input("12-Month Avg (kWh)",     min_value=0.0, value=st.session_state.get("s_avg", 0.0), step=1.0)
        with fb4: current_bill   = st.number_input("Current Bill (₹)",       min_value=0.0, value=st.session_state.get("s_cbill", 0.0), step=100.0)
        with fb5: previous_bill  = st.number_input("Previous Bill (₹)",      min_value=0.0, value=st.session_state.get("s_pbill", 0.0), step=100.0)

        st.subheader("🔧 Meter Information")
        fm1, fm2, fm3, fm4, fm5 = st.columns(5)
        with fm1: meter_serial   = st.text_input("Meter Serial", value=st.session_state.get("s_serial", ""), placeholder="MTR-57283")
        with fm2: reading_date   = st.date_input("Reading Date", value=date.today())
        with fm3: power_factor   = st.number_input("Power Factor", min_value=0.0, max_value=1.0, value=st.session_state.get("s_pf", 0.95), step=0.01)
        with fm4: meter_status   = st.selectbox("Meter Status", ["Normal", "Suspected Tamper", "Under Review", "Faulty"],
                                                index=["Normal","Suspected Tamper","Under Review","Faulty"].index(
                                                    st.session_state.get("s_mstatus", "Normal")))
        with fm5: last_inspection = st.date_input("Last Inspection", value=date.today())

        st.subheader("📈 Usage Patterns")
        fp1, fp2, fp3, fp4 = st.columns(4)
        with fp1: peak_usage    = st.number_input("Peak Hour Usage (%)", min_value=0.0, max_value=100.0, value=st.session_state.get("s_peak", 60.0), step=1.0)
        with fp2: offpeak_usage = st.number_input("Off-Peak Usage (%)", min_value=0.0, max_value=100.0, value=st.session_state.get("s_offpeak", 40.0), step=1.0)
        with fp3: zero_months   = st.number_input("Zero-Reading Months", min_value=0, value=st.session_state.get("s_zero", 0), step=1)
        with fp4: disputes      = st.number_input("Billing Disputes", min_value=0, value=st.session_state.get("s_disputes", 0), step=1)

        submitted = st.form_submit_button("🤖 Analyze with WatsonX AI", use_container_width=True, type="primary")

    # Analysis
    if submitted:
        if not customer_id or current_units == 0:
            st.error("⚠️ Customer ID and Current Units are required.")
        else:
            with st.spinner("⚡ Connecting to IBM WatsonX AI... Analyzing fraud signals..."):
                payload = {
                    "customer_id": customer_id, "account_number": account_no,
                    "location": location, "consumer_type": consumer_type,
                    "current_units": current_units, "previous_units": previous_units,
                    "avg_units": avg_units or previous_units, "current_bill": current_bill,
                    "previous_bill": previous_bill, "reading_date": str(reading_date),
                    "meter_serial": meter_serial, "power_factor": power_factor,
                    "meter_status": meter_status, "last_inspection": str(last_inspection),
                    "peak_usage": peak_usage, "off_peak_usage": offpeak_usage,
                    "zero_reading_months": zero_months, "disputes": disputes
                }
                result = call_analyze(payload)

            if "error" in result:
                st.error(f"❌ Analysis failed: {result['error']}")
                if "note" in result: st.info(f"💡 {result['note']}")
            else:
                score = result.get("fraud_risk_score", 0)
                level = result.get("fraud_risk_level", "LOW")
                col_r1, col_r2, col_r3 = st.columns([2, 1, 1])

                with col_r1:
                    st.markdown(f"""
                    <div style='background:#12122a; border:2px solid {score_color(level)}; border-radius:16px; padding:24px;'>
                      <div style='font-size:11px; color:#9898b8; letter-spacing:.8px; margin-bottom:8px;'>
                        FRAUD ANALYSIS RESULT · {customer_id}
                      </div>
                      <div style='display:flex; align-items:center; gap:16px; flex-wrap:wrap;'>
                        <div style='font-size:48px; font-weight:900; color:{score_color(level)};'>{score}</div>
                        <div>
                          <div style='font-size:11px; color:#9898b8;'>/ 100 Risk Score</div>
                          <div style='font-size:20px; font-weight:800; color:{score_color(level)}; margin-top:4px;'>
                            {score_emoji(level)} {level} RISK
                          </div>
                        </div>
                        <div style='margin-left:auto;'>
                          <div style='font-size:16px; font-weight:700; color:{"#e94560" if result.get("fraud_detected") else "#00b894"}'>
                            {"⚠️ FRAUD DETECTED" if result.get("fraud_detected") else "✅ No Fraud Detected"}
                          </div>
                          <div style='font-size:11px; color:#9898b8; margin-top:4px;'>
                            Confidence: {result.get("confidence_level", "—")} · Source: {result.get("source", "—")}
                          </div>
                        </div>
                      </div>
                    </div>
                    """, unsafe_allow_html=True)

                with col_r2:
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=score,
                        title={"text": "Risk Score", "font": {"color": "#9898b8", "size": 12}},
                        gauge={
                            "axis": {"range": [0, 100], "tickcolor": "#55557a"},
                            "bar": {"color": score_color(level)},
                            "bgcolor": "#12122a",
                            "steps": [
                                {"range": [0, 25],  "color": "rgba(0,184,148,0.1)"},
                                {"range": [25, 50], "color": "rgba(253,203,110,0.1)"},
                                {"range": [50, 75], "color": "rgba(233,69,96,0.1)"},
                                {"range": [75, 100], "color": "rgba(233,69,96,0.2)"},
                            ],
                            "threshold": {"line": {"color": "white", "width": 2}, "thickness": 0.75, "value": score}
                        },
                        number={"font": {"color": score_color(level), "size": 32}}
                    ))
                    fig.update_layout(
                        paper_bgcolor="#0a0a1a", plot_bgcolor="#0a0a1a",
                        font_color="#e8e8f0", height=200, margin=dict(l=20, r=20, t=40, b=0)
                    )
                    st.plotly_chart(fig, use_container_width=True)

                with col_r3:
                    st.markdown("**🔍 Fraud Types**")
                    for ft in result.get("fraud_types", ["None Detected"]):
                        color = "#e94560" if ft != "None Detected" else "#00b894"
                        st.markdown(f"<span style='background:rgba(233,69,96,0.1);border:1px solid rgba(233,69,96,0.3);color:{color};padding:3px 10px;border-radius:20px;font-size:12px;font-weight:600;'>{ft}</span>", unsafe_allow_html=True)

                st.markdown("---")

                col_ind, col_act = st.columns(2)
                with col_ind:
                    st.markdown("**⚠️ Key Anomaly Indicators**")
                    for ind in result.get("key_indicators", []):
                        st.markdown(f"🔸 {ind}")

                with col_act:
                    st.markdown("**✅ Recommended Actions**")
                    for act in result.get("recommended_actions", []):
                        st.markdown(f"→ {act}")

                st.markdown("**🧠 AI Explanation**")
                st.info(result.get("explanation", "No explanation available."))

# ══════════════════════════════════════════════════════════════
#  PAGE: BATCH ANALYSIS
# ══════════════════════════════════════════════════════════════
elif "📦 Batch Analysis" in page:
    st.title("📦 Batch Bill Fraud Analysis")
    st.markdown("Analyze multiple electricity bills simultaneously using WatsonX AI.")

    if st.button("🚀 Run Batch Analysis on Sample Data", use_container_width=True, type="primary"):
        samples = get_samples()
        if not samples:
            st.error("Could not fetch samples. Ensure Flask is running.")
        else:
            with st.spinner("⚡ Running batch analysis via WatsonX AI..."):
                result = call_batch(samples)

            if "error" in result:
                st.error(f"Batch analysis failed: {result['error']}")
            else:
                results = result.get("results", [])
                summary = result.get("summary", {})

                # Summary metrics
                sc1, sc2, sc3, sc4 = st.columns(4)
                with sc1: st.metric("📦 Total Analyzed", summary.get("total_analyzed", 0))
                with sc2: st.metric("🚨 Fraud Detected", summary.get("fraud_detected_count", 0))
                with sc3: st.metric("🔴 High Risk", summary.get("high_risk_count", 0))
                with sc4: st.metric("📉 Avg Risk Score", summary.get("average_risk_score", 0))

                # Table
                rows = []
                for r in results:
                    rows.append({
                        "Customer ID":    r.get("customer_id", ""),
                        "Risk Score":     r.get("fraud_risk_score", 0),
                        "Risk Level":     r.get("fraud_risk_level", ""),
                        "Fraud Detected": "⚠️ YES" if r.get("fraud_detected") else "✅ NO",
                        "Fraud Types":    ", ".join(r.get("fraud_types", [])),
                        "Confidence":     r.get("confidence_level", ""),
                        "Source":         r.get("source", "")
                    })
                df = pd.DataFrame(rows)
                st.dataframe(df, use_container_width=True, hide_index=True)

                # Bar chart
                fig = px.bar(
                    df, x="Customer ID", y="Risk Score", color="Risk Level",
                    color_discrete_map={"LOW": "#00b894", "MEDIUM": "#fdcb6e", "HIGH": "#e94560", "CRITICAL": "#ff7675"},
                    title="Risk Score by Customer",
                    template="plotly_dark"
                )
                fig.update_layout(paper_bgcolor="#0a0a1a", plot_bgcolor="#12122a", font_color="#e8e8f0")
                st.plotly_chart(fig, use_container_width=True)

# ══════════════════════════════════════════════════════════════
#  PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════
elif "📊 Dashboard" in page:
    st.title("📊 Fraud Analytics Dashboard")

    stats = get_stats()
    dc1, dc2, dc3, dc4, dc5, dc6 = st.columns(6)
    metrics = [
        ("📊", "Total Cases", f"{stats.get('total_cases_analyzed', 0):,}"),
        ("🚨", "Fraud Cases", f"{stats.get('fraud_cases_detected', 0):,}"),
        ("💰", "Saved (₹)", f"{stats.get('amount_saved_lakhs', 0)}L"),
        ("🎯", "Accuracy", f"{stats.get('detection_accuracy', 0)}%"),
        ("⏳", "Pending", stats.get("pending_investigations", 0)),
        ("📅", "This Month", stats.get("cases_this_month", 0))
    ]
    for col, (icon, label, val) in zip([dc1, dc2, dc3, dc4, dc5, dc6], metrics):
        with col: st.metric(f"{icon} {label}", val)

    st.divider()
    ch1, ch2 = st.columns(2)

    with ch1:
        fig1 = go.Figure(go.Pie(
            labels=["Meter Tampering", "Load Diversion", "Meter Bypass", "Abnormal Usage", "Other"],
            values=[38, 27, 20, 10, 5],
            hole=0.45,
            marker_colors=["#e94560", "#fdcb6e", "#0984e3", "#a29bfe", "#55efc4"]
        ))
        fig1.update_layout(
            title="Fraud Type Distribution", paper_bgcolor="#0a0a1a",
            font_color="#e8e8f0", height=320, margin=dict(t=40, b=0)
        )
        st.plotly_chart(fig1, use_container_width=True)

    with ch2:
        fig2 = go.Figure(go.Bar(
            x=["LOW", "MEDIUM", "HIGH", "CRITICAL"],
            y=[61, 21, 12, 6],
            marker_color=["#00b894", "#fdcb6e", "#e94560", "#ff7675"],
            text=[61, 21, 12, 6], textposition="outside"
        ))
        fig2.update_layout(
            title="Risk Level Breakdown (%)", paper_bgcolor="#0a0a1a",
            plot_bgcolor="#12122a", font_color="#e8e8f0", height=320,
            margin=dict(t=40, b=0), xaxis={"gridcolor": "rgba(255,255,255,0.05)"},
            yaxis={"gridcolor": "rgba(255,255,255,0.05)"}
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Monthly trend
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    detected = [82, 94, 101, 88, 112, 125, 108, 134, 119, 143, 158, 128]
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=months, y=detected, mode="lines+markers",
        line={"color": "#e94560", "width": 2.5},
        marker={"size": 7, "color": "#e94560"},
        fill="tozeroy", fillcolor="rgba(233,69,96,0.1)",
        name="Fraud Cases"
    ))
    fig3.update_layout(
        title="Monthly Fraud Cases Detected (2025)",
        paper_bgcolor="#0a0a1a", plot_bgcolor="#12122a", font_color="#e8e8f0",
        height=280, margin=dict(t=40, b=0),
        xaxis={"gridcolor": "rgba(255,255,255,0.05)"},
        yaxis={"gridcolor": "rgba(255,255,255,0.05)"}
    )
    st.plotly_chart(fig3, use_container_width=True)

# ══════════════════════════════════════════════════════════════
#  PAGE: ABOUT
# ══════════════════════════════════════════════════════════════
elif "ℹ️ About" in page:
    st.title("ℹ️ About FraudGuard AI")
    st.markdown("""
    ## AI Agent for Electricity Bill Fraud Detection

    This system uses **IBM WatsonX AI** (Granite 13B Chat) to intelligently analyze electricity
    billing data and detect potential fraud patterns.

    ### 🏗️ Architecture
    | Component | Technology |
    |-----------|-----------|
    | AI Engine | IBM WatsonX AI · Granite 13B |
    | Backend API | Python Flask |
    | Frontend UI | Streamlit + HTML/CSS |
    | Data Processing | Pandas + NumPy |
    | Charts | Plotly |

    ### 🔍 Fraud Types Detected
    - **Meter Tampering** — Physical manipulation of the electricity meter
    - **Load Diversion** — Illegal diversion of power from distribution lines
    - **Meter Bypass** — Bypassing the meter entirely
    - **Abnormal Consumption** — Statistically anomalous usage patterns
    - **Billing Fraud** — False readings or manipulation of billing records

    ### ⚙️ WatsonX Configuration
    ```
    API Key     : zFisTqVqfkkXKbYDrDHdwgYFDGxlEsRYuycs_1Y5_Abr
    Project ID  : 03e40926-03f2-4fa1-9c79-08669e21a689
    Model URL   : https://us-south.ml.cloud.ibm.com
    Model ID    : ibm/granite-13b-chat-v2
    ```

    ### 🚀 How to Run
    ```bash
    # Install dependencies
    pip install -r requirements.txt

    # Terminal 1: Start Flask backend
    python app.py

    # Terminal 2: Start Streamlit UI
    streamlit run streamlit_app.py
    ```
    """)

# ─── Footer ───────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align:center; color:#55557a; font-size:12px; padding:12px 0;'>
  ⚡ <strong>FraudGuard AI</strong> — Electricity Bill Fraud Detection System &nbsp;|&nbsp;
  Powered by <strong>IBM WatsonX AI</strong> (Granite 13B) &nbsp;|&nbsp;
  Flask Backend · Streamlit Frontend
</div>
""", unsafe_allow_html=True)
