"""
WatsonX AI Integration Module
Handles all interactions with IBM WatsonX API for fraud detection analysis
"""

import requests
import json
from config import WATSONX_API_KEY, WATSONX_PROJECT_ID, WATSONX_URL, WATSONX_MODEL_ID


class WatsonXAgent:
    def __init__(self):
        self.api_key = WATSONX_API_KEY
        self.project_id = WATSONX_PROJECT_ID
        self.base_url = WATSONX_URL
        self.model_id = WATSONX_MODEL_ID
        self.iam_token = None

    def get_iam_token(self):
        """Fetch IAM Bearer token from IBM Cloud"""
        iam_url = "https://iam.cloud.ibm.com/identity/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "urn:ibm:params:oauth:grant-type:apikey",
            "apikey": self.api_key
        }
        response = requests.post(iam_url, headers=headers, data=data, timeout=30)
        response.raise_for_status()
        self.iam_token = response.json()["access_token"]
        return self.iam_token

    def analyze_fraud(self, bill_data: dict) -> dict:
        """
        Send electricity bill data to WatsonX for fraud analysis
        Returns structured fraud analysis result
        """
        try:
            token = self.get_iam_token()

            prompt = self._build_fraud_prompt(bill_data)

            url = f"{self.base_url}/ml/v1/text/generation?version=2023-05-29"
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            payload = {
                "model_id": self.model_id,
                "project_id": self.project_id,
                "input": prompt,
                "parameters": {
                    "decoding_method": "greedy",
                    "max_new_tokens": 800,
                    "min_new_tokens": 100,
                    "temperature": 0.3,
                    "repetition_penalty": 1.1
                }
            }

            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()

            generated_text = result["results"][0]["generated_text"]
            return self._parse_fraud_response(generated_text, bill_data)

        except requests.exceptions.RequestException as e:
            return self._fallback_analysis(bill_data, str(e))

    def _build_fraud_prompt(self, data: dict) -> str:
        """Build a structured prompt for fraud detection"""
        return f"""You are an expert AI agent specializing in electricity bill fraud detection for utility companies.

Analyze the following electricity consumption data and bill information for potential fraud indicators:

CUSTOMER INFORMATION:
- Customer ID: {data.get('customer_id', 'N/A')}
- Account Number: {data.get('account_number', 'N/A')}
- Location: {data.get('location', 'N/A')}
- Consumer Type: {data.get('consumer_type', 'Residential')}

BILLING DATA:
- Current Month Units (kWh): {data.get('current_units', 0)}
- Previous Month Units (kWh): {data.get('previous_units', 0)}
- Average Monthly Units (Last 12 months, kWh): {data.get('avg_units', 0)}
- Current Bill Amount (₹): {data.get('current_bill', 0)}
- Previous Bill Amount (₹): {data.get('previous_bill', 0)}

METER INFORMATION:
- Meter Reading Date: {data.get('reading_date', 'N/A')}
- Meter Serial Number: {data.get('meter_serial', 'N/A')}
- Power Factor: {data.get('power_factor', 1.0)}
- Meter Status: {data.get('meter_status', 'Normal')}
- Last Meter Inspection: {data.get('last_inspection', 'N/A')}

USAGE PATTERNS:
- Peak Hour Usage (%): {data.get('peak_usage', 0)}
- Off-Peak Hour Usage (%): {data.get('off_peak_usage', 0)}
- Consecutive Zero-Reading Months: {data.get('zero_reading_months', 0)}
- Billing Disputes Filed: {data.get('disputes', 0)}

Provide a comprehensive fraud analysis in the following JSON format:
{{
  "fraud_risk_score": <0-100 integer>,
  "fraud_risk_level": "<LOW/MEDIUM/HIGH/CRITICAL>",
  "fraud_detected": <true/false>,
  "fraud_types": ["<list of detected fraud types if any>"],
  "key_indicators": ["<list of top 5 suspicious indicators>"],
  "explanation": "<detailed 3-4 sentence explanation of findings>",
  "recommended_actions": ["<list of 3-5 recommended actions>"],
  "confidence_level": "<LOW/MEDIUM/HIGH>"
}}

Respond ONLY with the JSON object, no additional text."""

    def _parse_fraud_response(self, text: str, bill_data: dict) -> dict:
        """Parse WatsonX response and extract structured fraud data"""
        try:
            start = text.find('{')
            end = text.rfind('}') + 1
            if start != -1 and end > start:
                json_str = text[start:end]
                parsed = json.loads(json_str)
                parsed['status'] = 'success'
                parsed['source'] = 'watsonx_ai'
                return parsed
        except (json.JSONDecodeError, KeyError):
            pass
        return self._fallback_analysis(bill_data, "Response parsing failed")

    def _fallback_analysis(self, data: dict, error: str = "") -> dict:
        """Rule-based fallback fraud analysis when API is unavailable"""
        score = 0
        indicators = []
        fraud_types = []

        current = float(data.get('current_units', 0))
        previous = float(data.get('previous_units', 0))
        avg = float(data.get('avg_units', 0))
        power_factor = float(data.get('power_factor', 1.0))
        zero_months = int(data.get('zero_reading_months', 0))
        disputes = int(data.get('disputes', 0))

        if previous > 0:
            change = ((current - previous) / previous) * 100
            if change > 150:
                score += 30
                indicators.append(f"Sudden usage spike of {change:.1f}% from previous month")
                fraud_types.append("Meter Tampering")
            elif change < -70:
                score += 20
                indicators.append(f"Sudden drop of {abs(change):.1f}% — possible meter bypass")
                fraud_types.append("Meter Bypass")

        if avg > 0 and current > avg * 2.5:
            score += 25
            indicators.append(f"Usage {current} kWh is {(current/avg):.1f}x above 12-month average")
            fraud_types.append("Abnormal Consumption")

        if power_factor < 0.75:
            score += 20
            indicators.append(f"Low power factor ({power_factor}) suggests illegal load diversion")
            fraud_types.append("Load Diversion")

        if zero_months >= 2:
            score += 15
            indicators.append(f"{zero_months} consecutive zero-reading months — meter may be tampered")
            fraud_types.append("Meter Tampering")

        if disputes >= 3:
            score += 10
            indicators.append(f"{disputes} billing disputes filed — repeated complaint pattern")

        score = min(score, 100)

        if score >= 70:
            level = "CRITICAL"
        elif score >= 50:
            level = "HIGH"
        elif score >= 25:
            level = "MEDIUM"
        else:
            level = "LOW"

        return {
            "fraud_risk_score": score,
            "fraud_risk_level": level,
            "fraud_detected": score >= 50,
            "fraud_types": list(set(fraud_types)) if fraud_types else ["None Detected"],
            "key_indicators": indicators if indicators else ["No significant anomalies detected"],
            "explanation": f"Rule-based analysis (WatsonX unavailable: {error}). "
                           f"Risk score {score}/100 based on {len(indicators)} anomaly indicators found.",
            "recommended_actions": [
                "Schedule a physical meter inspection" if score >= 50 else "Continue routine monitoring",
                "Cross-verify meter readings with field agent" if score >= 50 else "No immediate action required",
                "Review historical consumption data",
                "Notify billing department" if score >= 70 else "Flag for review in next cycle"
            ],
            "confidence_level": "MEDIUM",
            "status": "fallback",
            "source": "rule_based_engine"
        }
