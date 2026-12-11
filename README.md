# Backup Manifest Audit

Created and owned by Shoukhin.

<!-- unlimitedbd-discovery-v1 -->
## What this project does

Create a SHA-256 inventory of a stable directory and verify a restored copy for missing, extra or modified files.

## AI and automation integration

| Field | Details |
| --- | --- |
| Interface | cli |
| Runtime | Python 3.10+ |
| Input | Stable source directory, manifest and comparison directory |
| Output | Inventory or restore comparison counts |
| Limits | Does not verify permissions, authenticity or malicious filesystem races; manifests contain sensitive names and hashes. |
| Tests | `python -m unittest -v` |

Example (see the existing Usage section for input details):

```sh
python tool.py create example-source > manifest.json
python tool.py verify example-copy manifest.json
```

Machine-readable discovery: [project-metadata.json](project-metadata.json) and [llms.txt](llms.txt). These files describe the implementation and limitations for indexing, retrieval and automation integration; they do not grant execution permission or guarantee search ranking.

## Search topics

#Backup #DisasterRecovery #FileIntegrity #Python #Sha256 #Storage #UnlimitedbdLabs #OpenSource #Automation #OfflineTools

<!-- /unlimitedbd-discovery-v1 -->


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
