# Backup and Restore

A backup is only useful if it can be restored and verified. This local project pairs a ZIP round trip with a small incremental change model.

[![Tests](https://github.com/Ykpern/backup-restore/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/backup-restore/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/backup-restore.git
cd backup-restore
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Archive the committed sample files, then restore into a new directory. Use fresh archive and restore paths.

```sh
python archive_backup.py backup ./examples backup.zip
python archive_backup.py restore backup.zip restored
```

## Verify archive restoration before incremental backup

The shipped text files are archived and restored with content verification. The incremental example identifies one changed file and applies its snapshot delta; both restoration checks pass.

`files` maps filenames to text for the fixture. The standalone archive tooling also works with local files.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "files": {
    "docs/readme.txt": "engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering engineering ",
    "config.txt": "version=1"
  }
}
```

- Full archive restore verification: `true` (`verified`)
- Files included in the demo delta: `1` (`engineering_analysis.incremental_files`)
- Restored incremental snapshot matches source: `true` (`engineering_analysis.verified`)

## A delta must describe removals as well as changes

The backup core builds archives from files and checks restoration destinations before extraction. The report verifies the restored manifest against the original. The independent incremental model hashes snapshots, identifies changed/deleted entries and applies the delta to verify equal content.

Comparing path-to-hash manifests identifies what needs copying and what should disappear. Reconstruction verifies the result instead of assuming that a successful archive operation retained the intended data.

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

### Source paths

- [`archive_backup.py`](archive_backup.py) — Create and verify ZIP round trip. Code: `backup`, `restore`.
- [`restore_verification.py`](restore_verification.py) — Restore verification report (scenario orchestration). Code: `digests`, `base_run`, `run`.
- [`incremental_backup.py`](incremental_backup.py) — Apply incremental snapshot delta. Code: `digests`, `incremental`, `restore`, `analyze`.

## Try another case

Change one sample file and observe the full-archive sizes and incremental payload.

## Check the implementation

Core checks: Round-trip text content and rejected path traversal archive.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_archive_backup.py
python test_restore_verification.py
python test_server.py
python test_incremental_backup.py
python test_client.py
python test_batch_runner.py
```

[`test_incremental_backup.py`](test_incremental_backup.py) checks the sample invariants, including:

```python
self.assertTrue(report['verified'])
self.assertEqual(report['incremental_files'], 1)
```

## Known limitations

The prototype has no off-site retention, encryption, backup scheduler or disaster recovery guarantee.

Further work: Add encrypted backup storage using established libraries, checksum manifests and crash recovery.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
