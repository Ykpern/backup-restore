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
