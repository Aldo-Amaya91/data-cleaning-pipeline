#!/usr/bin/env bash
# organize_files.sh
#
# Purpose:
# - Normalize filenames (lowercase, underscores instead of spaces and hyphens)
# - Add a UTC timestamp
# - Copy the files into the raw/ folder (json_dump/ is never modified)

set -uo pipefail

RAW_DIR="raw"
DUMPS_DIR="json_dump"

# --- Daily logging setup ---
LOGS_DIR="logs"
TODAY="$(date -u +"%Y-%m-%d")"
log_file="$LOGS_DIR/$TODAY.log"
mkdir -p "$LOGS_DIR"

echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [organize_files.sh] START organizing files" >> "$log_file"
# ----------------------------

# Create raw directory if it doesn't exist
mkdir -p "$RAW_DIR"

# Clean up raw/ so the script is safely re-runnable
rm -f "$RAW_DIR"/*.json

# Ensure the loop does not fail if the folder is empty
shopt -s nullglob

for src in "$DUMPS_DIR"/*; do

    base="$(basename "$src")"

    # Skip README.md: it is not a product file
    if [[ "$base" == "README.md" ]]; then
        continue
    fi

    # Convert the filename to lowercase
    newname="$(echo "$base" | tr '[:upper:]' '[:lower:]')"

    # Replace spaces and hyphens with underscores
    newname="$(echo "$newname" | sed 's/[ -]/_/g')"

    # Remove the extension (the source mixes .json, .JSON, .Json, .txt...)
    name_without_ext="${newname%.*}"

    # UTC timestamp in the format YYYYMMDDTHHMMSSZ
    ts="$(date -u +"%Y%m%dT%H%M%SZ")"

    # Final filename: <clean_name>_<timestamp>.json
    final_name="${name_without_ext}_${ts}.json"

    # Copy (never move) the file, so json_dump/ stays untouched
    cp "$src" "$RAW_DIR/$final_name"

    # Log the copy with its source and destination paths
    echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [organize_files.sh] COPY $src -> $RAW_DIR/$final_name" >> "$log_file"

done

echo "$(date -u +"%Y-%m-%dT%H:%M:%SZ") [organize_files.sh] FINISH organizing files" >> "$log_file"
