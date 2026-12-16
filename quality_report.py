#!/usr/bin/env python3
"""
quality_report.py

Generate a quality report that summarizes the valid and invalid
files processed by the pipeline. The report is written to
dataset/quality_report.txt
"""

import os
import sys
import json
import glob
import datetime
import pandas as pd

# ---------- logging ----------
LOGS_DIR = "logs"
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
LOG_FILE = os.path.join(LOGS_DIR, f"{TODAY}.log")
os.makedirs(LOGS_DIR, exist_ok=True)


def log(message):
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - quality_report.py: {message}\n")
# -------------------

RAW_DIR = "raw"
INVALID_DIR = "invalid"
CLEAN_DIR = "clean"
ARCHIVE_DIR = "archive"
VALID_FILES = "valid_files.txt"
DATASET_FILE = os.path.join("dataset", "clean_products.csv")
REPORT_FILE = os.path.join("dataset", "quality_report.txt")


log("Starting data quality report")

# ---------- checking that the pipeline output exists -----------
for required in [VALID_FILES, DATASET_FILE]:
    if not os.path.exists(required):
        log(f"ERROR {required} not found - run the pipeline first")
        sys.exit(1)

# ---------- count files at each stage --------------
total = len(glob.glob(os.path.join(RAW_DIR, "*.json")))
invalid_files = sorted(glob.glob(os.path.join(INVALID_DIR, "*.json")))
cleaned = len(glob.glob(os.path.join(CLEAN_DIR, "*.json")))
archived = len(glob.glob(os.path.join(ARCHIVE_DIR, "*.json")))

valid = 0
with open(VALID_FILES) as f:
    for line in f:
        if line.strip():
            valid += 1

if total == 0:
    log("ERROR no files found in raw/ - run the pipeline first")
    sys.exit(1)

# ---------- why was each invalid file rejected? -------------
def rejection_reason(path):
    if os.path.getsize(path) == 0:
        return "file is empty"
    try:
        with open(path) as f:
            json.load(f)
    except json.JSONDecodeError:
        return "broken JSON"
    return "missing required fields"


# ---------- missing values in the final dataset ---------------
df = pd.read_csv(DATASET_FILE)
missing = df.isna().sum()

# ---------- writing the report ------------------
generated = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

lines = []
lines.append("DATA QUALITY REPORT")
lines.append(f"Generated: {generated}")
lines.append("")
lines.append("1. Files processed")
lines.append(f"   Files received (raw/):     {total}")
lines.append(f"   Valid files:               {valid} ({valid/total:.1%})")
lines.append(f"   Invalid files:             {len(invalid_files)} ({len(invalid_files) / total:.1%})")
lines.append(f"   Cleaned files (clean/):    {cleaned}")
lines.append(f"   Archive files (archive/):  {archived}")
lines.append(f"   Rows in the dataset CSV:   {len(df)}")
lines.append("")
lines.append("2. Invalid files and reasons")
for path in invalid_files:
    lines.append(f"   - {os.path.basename(path)}: {rejection_reason(path)}")
lines.append("")
lines.append("3. Missing values in the dataset")
for column, count in missing.items():
    lines.append(f"   {column:<12} {count}")


with open(REPORT_FILE, "w") as f:
    for line in lines:
        f.write(line + "\n")

log(f"REPORT written to {REPORT_FILE}")
