#!/usr/bin/env bash
#
# validate_and_route.sh
#
# Purpose:
# - Validate each JSON file in the raw/ directory (via validate_json.py)
# - List the valid files in valid_files.txt
# - Copy invalid files to invalid/ (quarantine)

set -uo pipefail

RAW_DIR="raw"
INVALID_DIR="invalid"
VALID_FILE_LIST="valid_files.txt"

# Create required directories
mkdir -p "$INVALID_DIR" "logs"

# Clean up invalid/ so the script is safely re-runnable
rm -f "$INVALID_DIR"/*.json

LOGS_DIR="logs"
TODAY="$(date -u +"%Y-%m-%d")"
log_file="$LOGS_DIR/$TODAY.log"

# Start with an empty list of valid files
> "$VALID_FILE_LIST"

for file in "$RAW_DIR"/*.json; do
    # Skip if the pattern matched nothing (raw/ has no JSON files)
    if [[ ! -e "$file" ]]; then
        continue
    fi

    echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [validate_and_route.sh] VALIDATING $file" >> "$log_file"

    # validate_json.py exits with 0 if the file is valid and 1 if it is not
    python3 validate_json.py "$file"
    status=$?

    if [[ "$status" -eq 0 ]]; then
        # Valid: add it to the list for the next stage
        echo "$file" >> "$VALID_FILE_LIST"
        echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [validate_and_route.sh] VALID $file" >> "$log_file"
    else
        # Invalid: copy it to the quarantine folder
        cp "$file" "$INVALID_DIR/"
        echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [validate_and_route.sh] INVALID $file -> copied to $INVALID_DIR/" >> "$log_file"
    fi

done
