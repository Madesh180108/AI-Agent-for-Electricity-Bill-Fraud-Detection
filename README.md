# FraudGuard AI — Electricity Bill Fraud Detection
## Powered by IBM WatsonX AI (Granite 13B)

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start Flask Backend (Terminal 1)
```bash
python app.py
# Running on http://localhost:5000
```

### 3. Start Streamlit UI (Terminal 2)
```bash
streamlit run streamlit_app.py
# Running on http://localhost:8501
```

### Or use the Windows batch file:
```
double-click start.bat
```

---

## 📁 Project Structure

```
madesh/
├── app.py                  # Flask REST API backend
├── watsonx_agent.py        # IBM WatsonX AI integration
├── streamlit_app.py        # Streamlit frontend UI
├── config.py               # Configuration & credentials
├── requirements.txt        # Python dependencies
├── start.bat               # One-click Windows launcher
├── templates/
│   └── index.html          # Flask HTML frontend
├── static/
│   ├── css/
│   │   ├── style.css           # Main Flask stylesheet
│   │   └── streamlit_theme.css # Streamlit injected theme
│   └── js/
│       └── main.js         # Flask frontend JavaScript
└── .streamlit/
    └── config.toml         # Streamlit theme config
```

---

## ⚙️ WatsonX Configuration

| Setting | Value |
|---------|-------|
| API Key | `zFisTqVqfkkXKbYDrDHdwgYFDGxlEsRYuycs_1Y5_Abr` |
| Project ID | `03e40926-03f2-4fa1-9c79-08669e21a689` |
| Data Center | `https://us-south.ml.cloud.ibm.com` |
| Model | `ibm/granite-13b-chat-v2` |

---

## 🌐 API Endpoints (Flask)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET  | `/` | Flask HTML UI |
| GET  | `/api/health` | Health check |
| POST | `/api/analyze` | Single bill fraud analysis |
| POST | `/api/batch-analyze` | Batch bill analysis |
| GET  | `/api/sample-data` | Sample bill records |
| GET  | `/api/stats` | Dashboard statistics |

---

## 🔍 Fraud Types Detected

- **Meter Tampering** — Physical manipulation of the electricity meter
- **Load Diversion** — Illegal diversion of power from distribution lines  
- **Meter Bypass** — Bypassing the meter entirely
- **Abnormal Consumption** — Statistically anomalous usage patterns
- **Billing Fraud** — False readings or billing record manipulation

---

## 🏗️ Technology Stack

| Layer | Technology |
|-------|-----------|
| AI Engine | IBM WatsonX AI · Granite 13B |
| Backend | Python Flask 3.0 + Flask-CORS |
| Frontend 1 | HTML5 + CSS3 + Vanilla JS |
| Frontend 2 | Streamlit 1.35 |
| Charts | Plotly 5 |
| Data | Pandas + NumPy |
