"""
Flask Backend API
Handles fraud detection endpoints and data processing
"""

from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import os
import json
import random
from datetime import datetime, timedelta
from watsonx_agent import WatsonXAgent
from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG

app = Flask(__name__)
CORS(app)

agent = WatsonXAgent()


# ─────────────────────────────────────────────
#  ROUTES
# ─────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "online",
        "service": "AI Agent Electricity Bill Fraud Detection",
        "timestamp": datetime.utcnow().isoformat(),
        "watsonx_model": "ibm/granite-13b-chat-v2"
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Main fraud analysis endpoint"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    required = ["customer_id", "current_units", "previous_units"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    result = agent.analyze_fraud(data)
    result["analyzed_at"] = datetime.utcnow().isoformat()
    result["customer_id"] = data.get("customer_id")
    return jsonify(result)


@app.route("/api/batch-analyze", methods=["POST"])
def batch_analyze():
    """Analyze multiple bills at once"""
    data = request.get_json()
    bills = data.get("bills", [])
    if not bills:
        return jsonify({"error": "No bills provided"}), 400

    results = []
    for bill in bills[:20]:   # cap at 20 per batch
        result = agent.analyze_fraud(bill)
        result["customer_id"] = bill.get("customer_id", "UNKNOWN")
        result["analyzed_at"] = datetime.utcnow().isoformat()
        results.append(result)

    summary = _build_batch_summary(results)
    return jsonify({"results": results, "summary": summary})


@app.route("/api/sample-data", methods=["GET"])
def sample_data():
    """Return diverse sample bill records for demo / testing"""
    profiles = [
        # Normal consumer
        {"consumer_type": "Residential", "avg_units": 300, "base_bill": 2400,
         "power_factor": 0.95, "disputes": 0, "meter_status": "Normal"},
        # Meter tampering suspect
        {"consumer_type": "Residential", "avg_units": 420, "base_bill": 3360,
         "power_factor": 0.62, "disputes": 2, "meter_status": "Suspected Tamper"},
        # Industrial fraud
        {"consumer_type": "Industrial", "avg_units": 8000, "base_bill": 56000,
         "power_factor": 0.88, "disputes": 4, "meter_status": "Under Review"},
        # Commercial bypass
        {"consumer_type": "Commercial", "avg_units": 1200, "base_bill": 9600,
         "power_factor": 0.71, "disputes": 1, "meter_status": "Normal"},
        # Clean residential
        {"consumer_type": "Residential", "avg_units": 180, "base_bill": 1440,
         "power_factor": 0.97, "disputes": 0, "meter_status": "Normal"},
    ]

    samples = []
    for i, p in enumerate(profiles, 1):
        variance = random.uniform(0.8, 2.8) if i in [2, 3, 4] else random.uniform(0.9, 1.1)
        current_units = int(p["avg_units"] * variance)
        prev_units = int(p["avg_units"] * random.uniform(0.85, 1.15))
        samples.append({
            "customer_id": f"CUST-{1000 + i}",
            "account_number": f"ACC-{random.randint(100000, 999999)}",
            "location": random.choice(["Chennai", "Mumbai", "Delhi", "Bangalore", "Hyderabad"]),
            "consumer_type": p["consumer_type"],
            "current_units": current_units,
            "previous_units": prev_units,
            "avg_units": p["avg_units"],
            "current_bill": int(current_units * 8),
            "previous_bill": int(prev_units * 8),
            "reading_date": (datetime.now() - timedelta(days=random.randint(0, 5))).strftime("%Y-%m-%d"),
            "meter_serial": f"MTR-{random.randint(10000, 99999)}",
            "power_factor": p["power_factor"],
            "meter_status": p["meter_status"],
            "last_inspection": (datetime.now() - timedelta(days=random.randint(60, 365))).strftime("%Y-%m-%d"),
            "peak_usage": random.randint(40, 80),
            "off_peak_usage": random.randint(20, 60),
            "zero_reading_months": 0 if i not in [2, 3] else random.randint(1, 3),
            "disputes": p["disputes"]
        })
    return jsonify({"samples": samples})


@app.route("/api/stats", methods=["GET"])
def stats():
    """Return dashboard statistics"""
    return jsonify({
        "total_cases_analyzed": random.randint(14820, 15000),
        "fraud_cases_detected": random.randint(1240, 1300),
        "amount_saved_lakhs": round(random.uniform(42.5, 50.0), 2),
        "detection_accuracy": round(random.uniform(96.5, 98.5), 1),
        "pending_investigations": random.randint(85, 120),
        "cases_this_month": random.randint(320, 450),
        "fraud_rate_percent": round(random.uniform(7.5, 9.5), 2)
    })


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────

def _build_batch_summary(results: list) -> dict:
    high_risk = [r for r in results if r.get("fraud_risk_level") in ["HIGH", "CRITICAL"]]
    fraud_detected = [r for r in results if r.get("fraud_detected")]
    scores = [r.get("fraud_risk_score", 0) for r in results]
    return {
        "total_analyzed": len(results),
        "fraud_detected_count": len(fraud_detected),
        "high_risk_count": len(high_risk),
        "average_risk_score": round(sum(scores) / len(scores), 1) if scores else 0,
        "fraud_rate_percent": round((len(fraud_detected) / len(results)) * 100, 1) if results else 0
    }


if __name__ == "__main__":
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
