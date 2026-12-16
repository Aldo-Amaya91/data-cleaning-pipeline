#!/usr/bin/env python3
"""
merge_to_dataset.py

Merge every cleaned JSON file in clean/ into a single CSV,
dataset/clean_products.csv, using pandas.
"""

import json
import os
import pandas as pd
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
    YYYY-MM-DDTHH:MM:SSZ - merge_to_dataset.py: <message>
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - merge_to_dataset.py: {message}\n")
# -----------------------------

CLEAN_DIR = "clean"
DATASET_DIR = "dataset"
OUTPUT_FILE = os.path.join(DATASET_DIR, "clean_products.csv")

# Create dataset directory if it doesn't exist
os.makedirs(DATASET_DIR, exist_ok=True)

rows = []

log("Starting dataset merge")

# Load every cleaned file, in sorted order so the CSV is stable between runs
for filename in sorted(os.listdir(CLEAN_DIR)):
    if not filename.endswith(".json"):
        continue

    file_path = os.path.join(CLEAN_DIR, filename)

    try:
        with open(file_path) as f:
            data = json.load(f)
        rows.append(data)
        log(f"LOADED {file_path}")

    except Exception as e:
        log(f"ERROR could not load {file_path}: {e}")

# Stop if there is nothing to merge
if not rows:
    log("ERROR no rows loaded - nothing to merge")
    sys.exit(1)

# ---------- pandas aggregation ----------
df = pd.DataFrame(rows)

# Light type cleanup: price as float, stock as integer (missing stock -> 0)
df["price"] = df["price"].astype(float)
df["stock"] = df["stock"].fillna(0).astype(int)

df.to_csv(OUTPUT_FILE, index=False)
log(f"WROTE {OUTPUT_FILE} with {len(df)} rows")

log("Merge complete")
