import json
from pathlib import Path

import pytest

from simweave.cli import main
from simweave.verification_diagnostic import (
    BundleVerificationDiagnostic,
    read_verification_diagnostic,
)


def test_schema_cli_and_missing_bundle_diagnostic(tmp_path, capsys):
    assert main(["sweep-bundle-diagnostic-schema"]) == 0
    schema = json.loads(capsys.readouterr().out)
    assert schema == BundleVerificationDiagnostic.model_json_schema()
    assert schema == json.loads(
        Path("schemas/bundle-verification-diagnostic.schema.json").read_text()
    )
    for command, exports in [("html", ["html"]), ("csv", ["csv"]), ("exports", ["html", "csv"])]:
        assert (
            main(
                [
                    f"sweep-bundle-verify-{command}",
                    str(tmp_path / "private"),
                    *exports,
                    "--diagnostics",
                ]
            )
            == 2
        )
        captured = capsys.readouterr()
        assert not captured.out
        response = read_verification_diagnostic(captured.err.encode())
        assert response.stage == "bundle"
        assert "private" not in captured.err


@pytest.mark.parametrize(
    "update",
    [{"stage": "private-path"}, {"schema_version": True}, {"error": "attested"}, {"extra": 1}],
)
def test_closed_claims(update):
    raw = {"schema_version": 1, "error": "verification_failed", "stage": "html"} | update
    with pytest.raises(ValueError):
        read_verification_diagnostic(json.dumps(raw).encode())


@pytest.mark.parametrize(
    "raw", [b"{}", b"[]", b" " * 4097, b'{"stage":"html","stage":"csv"}', b"\xff"]
)
def test_malformed(raw):
    with pytest.raises(ValueError):
        read_verification_diagnostic(raw)
