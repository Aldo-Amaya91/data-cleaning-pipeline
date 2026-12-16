#!/usr/bin/env python3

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
    TODO:
    Implement this function to write a timestamped log message
    to the daily log file.

    Format:
    YYYY-MM-DDTHH:MM:SSZ - validate_json.py: <message>
    """
    # TODO:
    # 1. Generate a UTC timestamp
    # 2. Open LOG_FILE in append mode
    # 3. Write the formatted log message
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - validate_json.py: {message}\n") 
# -----------------------------

# TODO:
# Check that exactly one command-line argument was provided.
# If not:
# - Write a log entry
# - Exit the script with a non-zero status
if len(sys.argv) != 2:
    log("ERROR: expected exactly one argument (the JSON filepath)")
    sys.exit(1) 

# TODO:
# Extract the file path from sys.argv.
path = sys.argv[1]

# TODO:
# Check if the file is empty.
# If it is:
# - Write a log entry
# - Exit the script with a non-zero status
if os.path.getsize(path) == 0:
    log(f"INVALID {path} - file is empty")
    sys.exit(1)

# TODO:
# Load the JSON file.
# If parsing fails:
# - Write a log entry
# - Exit the script with a non-zero status
try:
    with open(path) as f:
        data = json.load(f)
except json.JSONDecodeError:
    log(f"INVALID {path} - broken JSON")
    sys.exit(1)

# Check required fields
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
