# Backup Manifest Audit

Created and owned by Shoukhin.

A read-only directory inventory and restore comparison utility using SHA-256. It detects missing, extra and modified files and directories. It is intended for offline, stable backup copies, not adversarial or concurrently changing directories.

## Usage (Python 3.10+)

Generate a manifest **outside** the directory being inventoried, then verify another copy:

```sh
python tool.py create example-source > manifest.json
python tool.py verify example-copy manifest.json
python -m unittest -v
```

Exit status 0 means success or a matching inventory, 1 means a mismatch, and 2 means an invalid or unreadable input. Verification emits counts by default; use `--paths` to show relative paths. The manifest itself contains relative names and content hashes: treat it as private and use synthetic sample files for public demonstrations. Symlinks and special files are rejected; filenames with colons or backslashes are unsupported. File modification is checked during reading, but concurrent directory changes and malicious filesystem races are not fully detected. This is not a backup tool, a signature or proof of authenticity, nor a permissions, ACL, xattr or timestamp verifier. On Windows, use ordinary local directories without junctions or other reparse points.

## License
MIT. See LICENSE.
