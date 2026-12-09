"""Fixed export failure vocabulary; never includes paths or input values."""

import os
import stat
from pathlib import Path
from typing import Literal

from pydantic import field_validator

from simweave.contracts import Contract
from simweave.plan_bundle import decode_json

MAX_DIAGNOSTIC_BYTES = 4096


class BundleVerificationDiagnostic(Contract):
    schema_version: Literal[1]
    error: Literal["verification_failed"]
    stage: Literal["bundle", "identity", "sources", "html", "csv"]

    @field_validator("schema_version", mode="before")
    @classmethod
    def integer_version(cls, value):
        if type(value) is not int:
            raise ValueError("invalid diagnostic version")
        return value


def read_verification_diagnostic(raw: bytes) -> BundleVerificationDiagnostic:
    if len(raw) > MAX_DIAGNOSTIC_BYTES:
        raise ValueError("diagnostic exceeds byte limit")
    try:
        return BundleVerificationDiagnostic.model_validate(decode_json(raw))
    except (ValueError, RecursionError):
        raise ValueError("invalid verification diagnostic") from None


def check_diagnostic_file(path: Path) -> None:
    """Read only a stable regular diagnostic file; never follow artifact claims."""
    initial = path.lstat()
    if not stat.S_ISREG(initial.st_mode):
        raise ValueError("regular diagnostic file required")

    def open_record(filename, flags):
        return os.open(
            filename, flags | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        )

    with open(path, "rb", opener=open_record) as stream:
        opened = os.fstat(stream.fileno())
        if (
            not stat.S_ISREG(opened.st_mode)
            or not os.path.samestat(initial, opened)
            or opened.st_size > MAX_DIAGNOSTIC_BYTES
        ):
            raise ValueError("stable bounded diagnostic file required")
        raw = stream.read(MAX_DIAGNOSTIC_BYTES + 1)
        finished = os.fstat(stream.fileno())
        if len(raw) != opened.st_size or (opened.st_size, opened.st_mtime_ns) != (
            finished.st_size,
            finished.st_mtime_ns,
        ):
            raise ValueError("diagnostic changed during read")
    read_verification_diagnostic(raw)
