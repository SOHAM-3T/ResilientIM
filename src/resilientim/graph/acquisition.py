"""Opt-in dataset download with source and checksum provenance."""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from pathlib import PurePosixPath
from urllib.request import Request, urlopen
from zipfile import ZipFile

def download_dataset(url: str, destination: str | Path, *, sha256: str | None = None) -> dict:
    """Download a user-selected URL and write a JSON provenance sidecar."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    request = Request(url, headers={"User-Agent": "ResilientIM dataset acquisition"})
    digest = hashlib.sha256()
    with urlopen(request, timeout=60) as response, destination.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk); digest.update(chunk)
    actual = digest.hexdigest()
    if sha256 and actual.lower() != sha256.lower():
        destination.unlink(missing_ok=True)
        raise ValueError("Downloaded file SHA-256 did not match the requested digest")
    metadata = {"source_url": url, "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                "sha256": actual, "bytes": destination.stat().st_size}
    destination.with_suffix(destination.suffix + ".metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata

def extract_zip_member(archive: str | Path, member: str, destination: str | Path) -> dict:
    """Extract one named ZIP member and retain archive and member checksums."""
    archive, destination = Path(archive), Path(destination)
    member_path = PurePosixPath(member)
    if member_path.is_absolute() or ".." in member_path.parts:
        raise ValueError("member must be a safe archive-relative path")
    destination.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with ZipFile(archive) as bundle, bundle.open(member) as source, destination.open("wb") as target:
        while chunk := source.read(1024 * 1024):
            target.write(chunk); digest.update(chunk)
    archive_meta_path = archive.with_suffix(archive.suffix + ".metadata.json")
    metadata = {"archive_path": str(archive), "archive_member": member,
                "archive_metadata": json.loads(archive_meta_path.read_text(encoding="utf-8"))
                    if archive_meta_path.exists() else None,
                "sha256": digest.hexdigest(), "bytes": destination.stat().st_size}
    destination.with_suffix(destination.suffix + ".metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata
