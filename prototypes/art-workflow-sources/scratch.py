"""Shared locations for the art workflow-source prototype.

Every prototype script reads repository data read-only and writes only under SCRATCH (ignored tmp by default).
Set ART_PROTOTYPE_SCRATCH to an ignored folder to run a clean, independent copy.
"""
import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCRATCH = pathlib.Path(os.environ.get("ART_PROTOTYPE_SCRATCH") or ROOT / "tmp" / "base_model").resolve()
