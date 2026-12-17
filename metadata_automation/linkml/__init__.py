"""Health-RI LinkML SSOT pipeline alongside the legacy Excel converter."""

from pathlib import Path


def bundled_schema_dir() -> Path:
    """Locate JSON Schema contracts installed as ordinary package data."""
    return Path(__file__).resolve().parent / "schemas"


def resolve_schema_dir(root: Path, schema_dir: Path | None = None) -> Path:
    """Use bundled contracts by default; resolve explicit relative paths from root."""
    if schema_dir is None:
        return bundled_schema_dir()
    path = Path(schema_dir)
    return path if path.is_absolute() else Path(root) / path
