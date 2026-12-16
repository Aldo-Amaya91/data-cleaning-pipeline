# invalid/ — Stage 2 quarantine

Files that failed validation: empty files, broken JSON or missing required
fields. `validate_and_route.sh` copies them here and logs the reason, so they can
be fixed at the source. Regenerated on every run; its contents are not versioned.
