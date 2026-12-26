# Backup and Restore

[![Tests](https://github.com/Ykpern/backup-restore/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/backup-restore/actions/workflows/tests.yml)

A backup is only useful if it can be restored and verified. This local project pairs a ZIP round trip with a small incremental change model.

## How it works

The backup core builds archives from files and checks restoration destinations before extraction. The report verifies the restored manifest against the original. The independent incremental model hashes snapshots, identifies changed/deleted entries and applies the delta to verify equal content.

### Incremental snapshot verification

The main ZIP round trip verifies the full restore; the independent delta model reconstructs a snapshot from prior contents and changed/deleted paths.

```mermaid
flowchart LR
    A["Previous file snapshot"] --> B["Hash previous names and contents"]
    C["New file snapshot"] --> D["Hash current names and contents"]
    B --> E{"Path comparison"}
    D --> E
    E -->|Absent| F["Add deletion to delta"]
    E -->|New or modified| G["Add changed content"]
    E -->|Unchanged| H["Omit from delta"]
    F --> I["Apply delta to previous snapshot"]
    G --> I
    H --> I
    I --> J["Hash reconstructed snapshot"]
    D --> K["Compare restored and current digests"]
    J --> K
    K --> L["Incremental payload and verification"]
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/backup-restore.git
cd backup-restore
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Archive the committed sample files, then restore into a new directory. Use fresh archive and restore paths.

```sh
python archive_backup.py backup ./examples backup.zip
python archive_backup.py restore backup.zip restored
```

## Input and sample results

`files` maps filenames to text for the fixture. The standalone archive tooling also works with local files.

| Field | Shape in the fixture |
| --- | --- |
| `files` | object (2 keys) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "files": {
    "docs/readme.txt": "engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering ",
    "config.txt": "version=1"
  }
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `verified` | Full archive restore verification | `true` |
| `engineering_analysis.incremental_files` | Files included in the demo delta | `1` |
| `engineering_analysis.verified` | Restored incremental snapshot matches source | `true` |

The `engineering_analysis` section comes from `incremental_backup.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change one sample file and observe the full-archive sizes and incremental payload.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`archive_backup.py`](archive_backup.py) | Create and verify ZIP round trip. |
| [`restore_verification.py`](restore_verification.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`incremental_backup.py`](incremental_backup.py) | Apply incremental snapshot delta. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Round-trip text content and rejected path traversal archive.

The scenario and `incremental_backup.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_incremental_backup.py`](test_incremental_backup.py) pins the following sample expectations (excerpt):

```python
self.assertTrue(report['verified'])
self.assertEqual(report['incremental_files'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_archive_backup.py
python test_restore_verification.py
python test_server.py
python test_incremental_backup.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The prototype has no off-site retention, encryption, backup scheduler or disaster recovery guarantee.

A natural next step would be to add encrypted backup storage using established libraries, checksum manifests and crash recovery.
