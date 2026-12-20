"""
pipeline_log.py

Shared logging for the pipeline's Python scripts. Every call to log() appends
a UTC-timestamped line to the daily log file, logs/YYYY-MM-DD.log, tagged with
the name of the script that is running:

    YYYY-MM-DDTHH:MM:SSZ - <script name>: <message>

Usage:
    from pipeline_log import log
    log("Processing complete")
"""

import datetime
import os
import sys

LOGS_DIR = "logs"

# Name of the script that was launched (e.g. "process_jsons.py"), taken from
# the command line the same way argparse names a program
SCRIPT_NAME = os.path.basename(sys.argv[0])

# One log file per day (UTC), chosen when the script starts
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
LOG_FILE = os.path.join(LOGS_DIR, f"{TODAY}.log")
os.makedirs(LOGS_DIR, exist_ok=True)


def log(message):
    """
    Append a UTC-timestamped message to the daily log file.
    """
    timestamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - {SCRIPT_NAME}: {message}\n")
