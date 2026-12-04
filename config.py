import os

# WatsonX Configuration
WATSONX_API_KEY = "zFisTqVqfkkXKbYDrDHdwgYFDGxlEsRYuycs_1Y5_Abr"
WATSONX_PROJECT_ID = "03e40926-03f2-4fa1-9c79-08669e21a689"
WATSONX_URL = "https://us-south.ml.cloud.ibm.com"
WATSONX_MODEL_ID = "ibm/granite-13b-chat-v2"

# Flask Configuration
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
FLASK_DEBUG = True

# Fraud Detection Thresholds
HIGH_USAGE_THRESHOLD = 1500       # kWh per month
SPIKE_PERCENTAGE_THRESHOLD = 150  # % increase month-over-month
LOW_POWER_FACTOR_THRESHOLD = 0.75
METER_TAMPERING_SCORE = 7         # out of 10
UNUSUAL_HOUR_THRESHOLD = 3        # peak usage in odd hours
