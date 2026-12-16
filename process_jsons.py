#!/usr/bin/env python3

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
    TODO:
    Implement this function to write a timestamped log message
    to the daily log file.

    Format:
    YYYY-MM-DDTHH:MM:SSZ - process_jsons.py: <message>
    """
    # TODO:
    # 1. Generate a UTC timestamp
    # 2. Open LOG_FILE in append mode
    # 3. Write the formatted log message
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

# Clean and archive so the script is safely re-runnable
for name in os.listdir(CLEAN_DIR):
   if name.endswith(".json"):
       os.remove(os.path.join(CLEAN_DIR, name))
for name in os.listdir(ARCHIVE_DIR):
    if name.endswith(".json"):
        os.remove(os.path.join(ARCHIVE_DIR, name))

# ---------- load valid file list ----------
# TODO:
# Check if VALID_FILES exists.
# If it does not exist:
# - Write a log entry
# - Exit the script with a non-zero status
#
if not os.path.exists(VALID_FILES):
    log(f"ERROR: {VALID_FILES} not found")
    sys.exit(1)

# TODO:
# Open VALID_FILES and read all non-empty lines into a list called `files`.
#
files = []
with open(VALID_FILES) as f:
    for line in f:
        line = line.strip()
        if line:
            files.append(line)

# TODO:
# Write a log entry indicating how many files will be processed.
#
# log("...")
log(f"Found {len(files)} valid files to process")

# ---------- normalize one JSON ----------
def normalize_json(data):
    """
    Normalize a single JSON record into a consistent structure.
    """

    cleaned = {}
    product = data.get("product", {})

    # TODO:
    # Extract product_id.
    # Use the top-level key if present,
    # otherwise look inside data["product"]["id"].
    #
    cleaned["product_id"] = data.get("product_id", product.get("id"))

    # TODO:
    # Extract name.
    # Use the top-level key if present,
    # otherwise look inside data["product"]["name"].
    #
    cleaned["name"] = data.get("name", product.get("name")).strip()

    # TODO:
    # Extract category.
    # Use "unknown" if not present.
    #
    cleaned["category"] = data.get("category", "unknown")

    # TODO:
    # Extract price and convert to float.
    # If conversion fails, use 0.0.
    #
    try:
        cleaned["price"] = float(data.get("price"))
    except (TypeError, ValueError):
        cleaned["price"] = 0.0

    # TODO:
    # Extract metadata fields:
    # - color
    # - stock (default to 0)
    #
    metadata = data.get("metadata", {})
    cleaned["color"] = metadata.get("color")
    try:
        cleaned["stock"] = int(metadata.get("stock", 0))
    except (TypeError, ValueError):
        cleaned["stock"] = 0


    # TODO:
    # Extract created_at.
    # Use metadata["created_at"] if present,
    # otherwise use metadata["created"].
    #
    cleaned["created_at"] = metadata.get("created_at", metadata.get("created"))

    return cleaned

# ---------- process each file ----------

# TODO:
# Loop over each file path in `files`.
#
for file_path in files:
    

    # TODO:
    # Extract the filename from the file path.
    #
    # filename = ...
    filename = os.path.basename(file_path)
    clean_path = os.path.join(CLEAN_DIR, filename)
    archive_path = os.path.join(ARCHIVE_DIR, filename)

    # TODO:
    # Open and load the JSON file.
    # If reading fails:
    # - Write a log entry
    # - Skip to the next file
    try:
        with open(file_path) as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError):
        log(f"ERROR could not read {file_path} - skipping")
        continue

    # Normalize, write and archive inside one try block: the original is
    # archived only if every previous step succeeded (all or nothing).
    try:
        # TODO:
        # Normalize the JSON data.
        #
        # cleaned_data = ...
        cleaned_data = normalize_json(data)

        # TODO:
        # Write the cleaned JSON to the clean/ directory with indent=2.
        with open(clean_path, "w") as f:
            json.dump(cleaned_data, f, indent=2)


        # TODO:
        # Write a log entry indicating the cleaned file was written.
        #
        # log("...")
        log(f"CLEANED {file_path} -> {clean_path}")

        # TODO:
        # Copy the original file to the archive/ directory.
        #
        # archive_path = ...
        shutil.copy(file_path, archive_path)

        # TODO:
        # Write a log entry indicating the file was archived.
        #
        # log("...")
        log(f"ARCHIVED {file_path} -> {archive_path}")

    except Exception as e:
        log(f"ERROR could not process {file_path}: {e} - not archived")
        if os.path.exists(clean_path):
            os.remove(clean_path)


# TODO:
# Write a log entry indicating that processing is complete.
#
log("Processing complete")
