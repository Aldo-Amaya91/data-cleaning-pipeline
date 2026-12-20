# Data Cleaning Pipeline — Bash & Python Automation

Automated pipeline that turns a folder of messy product files into one clean CSV
dataset ready for analysis. It normalizes inconsistent filenames, validates every
file, quarantines the ones that fail, unifies mixed JSON schemas and data types,
and keeps a full audit log of each run.

Five stages run from a single Bash entry point: filename normalization, validation
and routing, cleaning and archiving, merging with pandas, and an automated data
quality report. The pipeline processes whatever lands in `json_dump/`, one file at
a time, so new files are picked up on the next run.

## Pipeline

    json_dump/                    source files as received, never modified
       │  organize_files.sh       normalize filenames, add a UTC timestamp
       ▼
    raw/                          renamed copies
       │  validate_and_route.sh   + validate_json.py
       ├───────────────────────►  invalid/   rejected files, reason logged
       ▼
    valid_files.txt               files that passed validation
       │  process_jsons.py        unify the schema, convert types, trim text
       ▼
    clean/ + archive/             cleaned files + untouched originals
       │  merge_to_dataset.py     pandas
       ▼
    dataset/clean_products.csv    one row per product
       │  quality_report.py
       ▼
    dataset/quality_report.txt    validation, processing and missing-value summary

## Sample output

First rows of `dataset/clean_products.csv`. Gaps stay visible instead of being
filled, and `created_at` keeps the precision of each source file:

| product_id | name | category | price | color | stock | created_at |
|---|---|---|---|---|---|---|
| P001 | Running Shoes | footwear | 89.99 | blue | 34 | 2025-01-10T08:30:00Z |
| P002 | Wireless Mouse | electronics | 19.99 | black | 120 | 2025-01-10T09:10:00Z |
| P003 | Office Chair | furniture | 129.0 | | 15 | |
| P004 | Yoga Mat | fitness | 29.99 | green | 50 | 2025-01-12 |

Every run leaves a trace in `logs/YYYY-MM-DD.log`:

    2026-12-16T19:53:37Z [run_pipeline.sh] START pipeline
    2026-12-16T19:53:38Z - validate_json.py: INVALID raw/product_005_20261216T195338Z.json - broken JSON
    2026-12-16T19:53:38Z [validate_and_route.sh] INVALID raw/product_005_20261216T195338Z.json -> copied to invalid/
    2026-12-16T19:53:39Z - process_jsons.py: ARCHIVED raw/product_001_20261216T195337Z.json -> archive/product_001_20261216T195337Z.json
    2026-12-16T19:53:40Z - quality_report.py: REPORT written to dataset/quality_report.txt
    2026-12-16T19:53:40Z [run_pipeline.sh] FINISH pipeline

## Key findings

- **9.5% of the files failed validation.** Empty files, broken JSON and records
  missing required fields are copied to `invalid/` with the reason in the log, so
  they can be fixed at the source and re-run. The other 90.5% continue through
  the pipeline.
- **The source mixes two schemas.** 45% of the valid files nest `id` and `name`
  inside a `product` object; the rest store `product_id` and `name` at the top
  level. The creation date also changes key (`created` vs `created_at`). The
  cleaning stage maps both variants onto one flat schema.
- **Numbers often arrive as text.** 32% of prices and 16% of stock values were
  stored as strings and are converted to numbers; names are trimmed of extra
  whitespace. Every value could be parsed; one that could not would be left
  empty rather than set to 0.
- **Filenames follow no convention.** They mix four capitalizations (`product`,
  `Product`, `PRODUCT`, `PrOducT`) and three separators (space, hyphen,
  underscore), and only half end in a lowercase `.json`: the rest use `.JSON`,
  `.Json`, `.JSoN`, and one is even a `.txt` file with valid JSON inside. Stage 1
  renames every file to `product_NNN_<UTC timestamp>.json`.
- **Gaps are reported, not filled.** Missing colors or creation dates stay empty
  in the CSV, as would a missing or unreadable price or stock, and are counted in
  the quality report instead of being replaced with invented values. `created_at` also mixes precision: values from files that used
  `created` are date-only, while the rest are full UTC timestamps, so converting
  it to a single datetime type is the natural next step.

## Design decisions

- **The source is never modified.** Files are copied, never moved, so
  `json_dump/` stays an untouched snapshot and any run can start from scratch.
- **Safe to re-run.** Each stage replaces its previous output instead of adding
  to it, so running the pipeline twice gives the same result.
- **Rejected files are quarantined, not deleted.** They wait in `invalid/` with
  the reason in the log: empty file, broken JSON or missing required fields.
- **Missing numbers stay missing.** A price or stock that is absent or not
  numeric is stored as null, not 0, so averages and totals only use real values.
  Stock uses pandas' nullable integer type (`Int64`) to keep those gaps.
- **All or nothing per file.** Normalizing, writing to `clean/` and archiving run
  inside one `try` block. A file is archived only if every step succeeded;
  otherwise its partial output is removed, the error is logged and the run moves
  on to the next file.
- **Every step leaves a trace.** All scripts append UTC-timestamped entries to a
  daily log (`logs/YYYY-MM-DD.log`), and the Python scripts share one logging
  module (`pipeline_log.py`), so the format is defined in a single place. The
  orchestrator stops at the first failing stage with a non-zero exit code
  (`set -e`), so the pipeline can be scheduled and monitored.

## Repository structure

| Path | Contents |
|---|---|
| `run_pipeline.sh` | Entry point: runs the five stages in order |
| `organize_files.sh` | Stage 1: normalizes filenames into `raw/` |
| `validate_and_route.sh`, `validate_json.py` | Stage 2: validates each file and routes it to `valid_files.txt` or `invalid/` |
| `process_jsons.py` | Stage 3: cleans each valid file into `clean/` and archives the original in `archive/` |
| `merge_to_dataset.py` | Stage 4: merges the clean files into `dataset/clean_products.csv` |
| `quality_report.py` | Stage 5: writes `dataset/quality_report.txt` |
| `pipeline_log.py` | Shared logging for the Python scripts |
| `json_dump/` | Sample input: product files as received |
| `dataset/` | Final dataset and data quality report |
| `raw/`, `invalid/`, `clean/`, `archive/`, `logs/` | Working folders, regenerated on every run (contents not versioned) |

## Techniques used

`set -e` orchestration · exit codes (`$?`) · filename normalization with `tr` and
`sed` · parameter expansion (`${name%.*}`) · loops over globs · JSON parsing and
validation (`json`, `try`/`except`) · command-line arguments (`sys.argv`,
`sys.exit`) · file handling (`os`, `shutil`, `glob`) · pandas (`DataFrame`,
`astype`, nullable `Int64`, `to_csv`, `isna`) · shared logging module with UTC
timestamps

## Running the pipeline

Requires a Unix shell (Linux, macOS or WSL) and Python 3:

    pip install -r requirements.txt
    ./run_pipeline.sh

Results land in `dataset/clean_products.csv` and `dataset/quality_report.txt`,
and every run is logged in `logs/YYYY-MM-DD.log`.

## Credits

Built on a project brief, script templates and sample data from Udacity's
*Programming for Data Science with Python* Nanodegree. The data quality report and
the all-or-nothing file processing were added beyond the original requirements.
