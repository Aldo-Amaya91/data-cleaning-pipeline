#!/usr/bin/env python3
"""
process_jsons.py

Normalize every valid JSON file into one flat schema, write it to clean/
and archive the untouched original in archive/. Each file is processed
all or nothing: it is archived only if normalizing and writing succeeded.
"""

import json
import os
import shutil
import datetime
import sys

# ---------- logging ----------
LOGS_DIR = "logs"
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
LOG_FILE = os.path.join(LOGS_DIR, f"{TODAY}.log")
os.makedirs(LOGS_DIR, exist_ok=True)

def log(message):
    """
    Append a UTC-timestamped message to the daily log file.

    Format:
    YYYY-MM-DDTHH:MM:SSZ - process_jsons.py: <message>
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - process_jsons.py: {message}\n")
# -----------------------------

RAW_DIR = "raw"
CLEAN_DIR = "clean"
ARCHIVE_DIR = "archive"
VALID_FILES = "valid_files.txt"

os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(ARCHIVE_DIR, exist_ok=True)

# Empty clean/ and archive/ so the script is safely re-runnable
for name in os.listdir(CLEAN_DIR):
    if name.endswith(".json"):
        os.remove(os.path.join(CLEAN_DIR, name))
for name in os.listdir(ARCHIVE_DIR):
    if name.endswith(".json"):
        os.remove(os.path.join(ARCHIVE_DIR, name))

# ---------- load valid file list ----------
# Stop if the validation stage has not produced its list
if not os.path.exists(VALID_FILES):
    log(f"ERROR: {VALID_FILES} not found")
    sys.exit(1)

# Read the non-empty lines of the list
files = []
with open(VALID_FILES) as f:
    for line in f:
        line = line.strip()
        if line:
            files.append(line)

log(f"Found {len(files)} valid files to process")

# ---------- normalize one JSON ----------
def normalize_json(data):
    """
    Normalize a single JSON record into a consistent, flat structure.
    """

    cleaned = {}
    product = data.get("product", {})

    # product_id: top-level key, or "id" inside the nested "product" object
    cleaned["product_id"] = data.get("product_id", product.get("id"))

    # name: top-level key, or inside "product"; extra whitespace is trimmed
    cleaned["name"] = data.get("name", product.get("name")).strip()

    # category: "unknown" if missing
    cleaned["category"] = data.get("category", "unknown")

    # price: converted to float; 0.0 if missing or not numeric
    try:
        cleaned["price"] = float(data.get("price"))
    except (TypeError, ValueError):
        cleaned["price"] = 0.0

    # metadata: color as is; stock as an integer (0 if missing or not numeric)
    metadata = data.get("metadata", {})
    cleaned["color"] = metadata.get("color")
    try:
        cleaned["stock"] = int(metadata.get("stock", 0))
    except (TypeError, ValueError):
        cleaned["stock"] = 0

    # created_at: some files use the key "created" instead
    cleaned["created_at"] = metadata.get("created_at", metadata.get("created"))

    return cleaned

# ---------- process each file ----------
for file_path in files:

    filename = os.path.basename(file_path)
    clean_path = os.path.join(CLEAN_DIR, filename)
    archive_path = os.path.join(ARCHIVE_DIR, filename)

    # Read the file; if it cannot be read, log it and move on to the next one
    try:
        with open(file_path) as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        log(f"ERROR could not read {file_path} - skipping")
        continue

    # Normalize, write and archive inside one try block: the original is
    # archived only if every previous step succeeded (all or nothing).
    try:
        cleaned_data = normalize_json(data)

        with open(clean_path, "w") as f:
            json.dump(cleaned_data, f, indent=2)
        log(f"CLEANED {file_path} -> {clean_path}")

        shutil.copy(file_path, archive_path)
        log(f"ARCHIVED {file_path} -> {archive_path}")

    except Exception as e:
        log(f"ERROR could not process {file_path}: {e} - not archived")
        # Remove the partially written clean file, if any
        if os.path.exists(clean_path):
            os.remove(clean_path)

log("Processing complete")
