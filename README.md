# Backup and Restore

Create a ZIP backup of a directory and safely restore files into a new destination. Rejects path traversal and does not overwrite existing files.

## Run

```sh
python app.py backup ./sample backup.zip
python app.py restore backup.zip restored
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Safe archive management

Build a ZIP from regular files and validate every destination path before restoring to a new directory.

## Data contract and behavior

The source and backup path must be separate. Restore refuses an existing destination and unsafe paths.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Round-trip text content and rejected path traversal archive.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add encrypted backup storage using established libraries, checksum manifests and crash recovery.
