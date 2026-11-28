#!/usr/bin/env python3
"""Export a linked Railway volume. Quiesce writes first; this is not an atomic snapshot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile


def export(destination, service, volume):
    destination = destination.resolve()
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if destination.exists():
        raise SystemExit("Destination already exists; choose a new backup filename.")
    base = ["railway", "volume", "--service", service, "files", "--volume", volume]
    result = subprocess.run(base + ["list", "/", "--json"], capture_output=True, text=True, check=True)
    listing = json.loads(result.stdout)
    with tempfile.TemporaryDirectory(prefix="silverbullet-backup-", dir=destination.parent) as directory:
        stage = Path(directory)
        for entry in listing["files"]:
            name = entry["name"]
            if name == "lost+found":
                continue
            if name in ("", ".", "..") or "/" in name or "\\" in name:
                raise RuntimeError("Invalid entry in volume listing")
            # Download individual root entries: the CLI cannot infer a filename for '/'.
            subprocess.run(base + ["download", entry["path"], str(stage / name), "--json"],
                           capture_output=True, text=True, check=True)
        for required in ["users.json", "spaces.json", "server.json", "spaces"]:
            if not (stage / required).exists():
                raise RuntimeError("Incomplete export: missing " + required)
        archive = stage / "backup.tar.gz"
        with tarfile.open(archive, "w:gz") as out:
            for entry in sorted(stage.iterdir()):
                if entry != archive:
                    out.add(entry, arcname=entry.name)
        archive.chmod(0o600)
        # Hard-link creation refuses to overwrite an existing destination.
        os.link(archive, destination)
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    return {"archive": str(destination), "sha256": digest, "bytes": destination.stat().st_size}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--service", default="SilverBullet")
    parser.add_argument("--volume", default="silverbullet-volume")
    args = parser.parse_args()
    print(json.dumps(export(args.archive, args.service, args.volume), indent=2))
