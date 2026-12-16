#!/bin/bash
#
# run_pipeline.sh
#
# Purpose:
# Run the full data processing pipeline from start to finish.
#
# NOTE:
# This file contains starter code only.
# You are expected to complete the TODO sections.

# Stop pipeline if any step fails
set -e

# Daily log file (same as the other scripts)
LOGS_DIR="logs"
TODAY="$(date -u +"%Y-%m-%d")"
log_file="$LOGS_DIR/$TODAY.log"
mkdir -p "$LOGS_DIR"

# TODO:
# Print a message indicating that the pipeline has started.
#
# echo "..."
echo "=== Pipeline started ==="
echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [run_pipeline.sh] START pipeline" >> "$log_file"

# TODO:
# Print a message indicating that the filename organization step is starting.
#
# echo "..."
echo "[1/5] Organizing filenames..."

# TODO:
# Run the organize_files.sh script.
#
./organize_files.sh

# TODO:
# Print a message indicating that the validation step is starting.
#
# echo "..."
echo "[2/5] Validating JSON files..."

# TODO:
# Run the validate_and_route.sh script.
#
./validate_and_route.sh

# TODO:
# Print a message indicating that the JSON processing step is starting.
#
# echo "..."
echo "[3/5] Cleaning and normalizing JSON data..."

# TODO:
# Run the process_jsons.py script.
python3 process_jsons.py


# TODO:
# Print a message indicating that dataset merging is starting.
#
# echo "..."
echo "[4/5] Merging cleaned data into the dataset"

# TODO:
# Run the merge_to_dataset.py script.
python3 merge_to_dataset.py

# Extra: generate the data quality report...
echo "[5/5] Generating data quality report..."
python3 quality_report.py

# TODO:
# Print a message indicating that the pipeline has completed successfully.
#
# echo "..."

echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [run_pipeline.sh] FINISH pipeline" >> "$log_file"
echo "=== Pipeline completed successfully ==="
