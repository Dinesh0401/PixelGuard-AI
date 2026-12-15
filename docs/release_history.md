# Release history and review acknowledgement

Record a completed responsive matrix in a local SQLite database:

```sh
python -m pixelguard.history --db artifacts/history.sqlite3 record build-001 artifacts/viewport-matrix/matrix.json
python -m pixelguard.history --db artifacts/history.sqlite3 list
python -m pixelguard.history --db artifacts/history.sqlite3 report artifacts/history.html
```

Run another matrix in a new output directory, record it with a new release identifier, and compare two recorded IDs:

```sh
python -m pixelguard.history --db artifacts/history.sqlite3 compare 1 2
```

The recorder checks matrix/report agreement, screenshot and available sidecar hashes, and engine/viewport provenance. Duplicate release identifiers are rejected. Changed-fraction deltas are only calculated when the reference source digest, configuration digest, engine, viewport and browser version match. A changed fraction is not a defect severity measure.

An authorized human may explicitly acknowledge a clean or review result after inspection:
```sh
python -m pixelguard.history --db artifacts/history.sqlite3 approve 1 --actor "Reviewer name" --reason "Reviewed intended change"
```

Suspected defects cannot be approved through this command. Acknowledgement does not replace screenshots, update the reference build, override CI, establish human identity, or authorize deployment. Incomplete captures must be repaired rather than used as new references. SQLite is a local mutable database, not a cryptographically signed or tamper-proof ledger. Preserve original reports and protect the local database and screenshots. No external data or production model performance is established by this feature.
