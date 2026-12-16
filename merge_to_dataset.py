#!/usr/bin/env python3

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
    TODO:
    Implement this function to write a timestamped log message
    to the daily log file.

    The log format should be:
    YYYY-MM-DDTHH:MM:SSZ - merge_to_dataset.py: <message>
    """
    # TODO:
    # 1. Generate a UTC timestamp
    # 2. Open LOG_FILE in append mode
    # 3. Write the formatted log message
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

# TODO:
# Write a log entry indicating that dataset merging has started.
#
log("Starting dataset merge")

for filename in sorted(os.listdir(CLEAN_DIR)):
    if not filename.endswith(".json"):
        continue

    file_path = os.path.join(CLEAN_DIR, filename)

    try:
        # TODO:
        # Open the JSON file and load its contents
        # Append the loaded dictionary to the `rows` list
        with open(file_path) as f:
            data = json.load(f)
        rows.append(data) 


        # TODO:
        # Write a log entry indicating the file was successfully loaded.
        log(f"LOADED {file_path}")

    except Exception as e:
        # TODO:
        # Write a log entry indicating the file failed to load.
        #
        log(f"ERROR could not load {file_path}: {e}")

# TODO:
# If no rows were loaded, log a message and exit the script with a non-zero status.
#
if not rows:
    log("ERROR no rows loaded - nothing to merge")
    sys.exit(1)

# ---------- pandas aggregation ----------

# TODO:
# Create a pandas DataFrame from the `rows` list.
#
# df = ...
df = pd.DataFrame(rows)

# TODO:
# Perform very light cleanup:
# - Ensure `price` is a float
# - Ensure `stock` is an integer (fill missing values with 0)
#
# df["price"] = ...
# df["stock"] = ...
df["price"] = df["price"].astype(float)
df["stock"] = df["stock"].fillna(0).astype(int)

# TODO:
# Write the DataFrame to OUTPUT_FILE as a CSV file.
# Do not include the index.
df.to_csv(OUTPUT_FILE, index=False)

# TODO:
# Write a log entry indicating that the dataset was written successfully.
log(f"WROTE {OUTPUT_FILE} with {len(df)} rows")

# TODO:
# Write a log entry indicating that the merge process is complete.
#
log(f"Merge complete")
