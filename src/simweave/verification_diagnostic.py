"""Fixed export failure vocabulary; never includes paths or input values."""

from typing import Literal

from pydantic import field_validator

from simweave.contracts import Contract
from simweave.plan_bundle import decode_json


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
    if len(raw) > 4096:
        raise ValueError("diagnostic exceeds byte limit")
    try:
        return BundleVerificationDiagnostic.model_validate(decode_json(raw))
    except (ValueError, RecursionError):
        raise ValueError("invalid verification diagnostic") from None
