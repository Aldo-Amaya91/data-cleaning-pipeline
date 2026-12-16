#!/usr/bin/env python3
"""
validate_json.py

Validate a single JSON file passed as an argument. Exits with 0 if the
file is valid and 1 if it is empty, broken or missing required fields.
Every result is written to the daily log.
"""

import json
import sys
import os
import datetime

# ---------- logging ----------
LOGS_DIR = "logs"
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
LOG_FILE = os.path.join(LOGS_DIR, f"{TODAY}.log")
os.makedirs(LOGS_DIR, exist_ok=True)

def log(message):
    """
    Append a UTC-timestamped message to the daily log file.

    Format:
    YYYY-MM-DDTHH:MM:SSZ - validate_json.py: <message>
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - validate_json.py: {message}\n")
# -----------------------------

# Exactly one argument is expected: the path of the JSON file
if len(sys.argv) != 2:
    log("ERROR: expected exactly one argument (the JSON filepath)")
    sys.exit(1)

path = sys.argv[1]

# Reject empty files
if os.path.getsize(path) == 0:
    log(f"INVALID {path} - file is empty")
    sys.exit(1)

# Reject files that are not valid JSON
try:
    with open(path) as f:
        data = json.load(f)
except json.JSONDecodeError:
    log(f"INVALID {path} - broken JSON")
    sys.exit(1)

# Check required fields (id and name can be top-level or inside "product")
product = data.get("product", {})

has_id = "product_id" in data or "id" in product
has_name = "name" in data or "name" in product
has_category = "category" in data
has_price = "price" in data
has_metadata = "metadata" in data

if not (has_id and has_name and has_category and has_price and has_metadata):
    log(f"INVALID {path} - missing required fields")
    sys.exit(1)

# All checks passed
log(f"VALID {path}")
sys.exit(0)
