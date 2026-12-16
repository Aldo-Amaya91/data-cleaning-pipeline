#!/bin/bash
#
# run_pipeline.sh
#
# Purpose:
# Run the full data processing pipeline from start to finish.
# The pipeline stops at the first failing stage and exits with a
# non-zero status, so it can be scheduled and monitored.

# Stop pipeline if any step fails
set -e

# Daily log file (same as the other scripts)
LOGS_DIR="logs"
TODAY="$(date -u +"%Y-%m-%d")"
log_file="$LOGS_DIR/$TODAY.log"
mkdir -p "$LOGS_DIR"

echo "=== Pipeline started ==="
echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [run_pipeline.sh] START pipeline" >> "$log_file"

# Stage 1: normalize filenames and copy the source files into raw/
echo "[1/5] Organizing filenames..."
./organize_files.sh

# Stage 2: validate each file and route it to valid_files.txt or invalid/
echo "[2/5] Validating JSON files..."
./validate_and_route.sh

# Stage 3: normalize the valid files into clean/ and archive the originals
echo "[3/5] Cleaning and normalizing JSON data..."
python3 process_jsons.py

# Stage 4: merge the clean files into a single CSV
echo "[4/5] Merging cleaned data into the dataset"
python3 merge_to_dataset.py

# Stage 5: generate the data quality report
echo "[5/5] Generating data quality report..."
python3 quality_report.py

echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [run_pipeline.sh] FINISH pipeline" >> "$log_file"
echo "=== Pipeline completed successfully ==="
