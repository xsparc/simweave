import json
import os

import pytest

from simweave.cli import main
from simweave.verification_diagnostic import MAX_DIAGNOSTIC_BYTES


@pytest.mark.parametrize("stage", ["bundle", "identity", "sources", "html", "csv"])
def test_saved_diagnostic_is_format_only(stage, tmp_path, capsys, monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("diagnostic check must not read or verify artifacts")

    monkeypatch.setattr("simweave.plan_bundle_cli.read_bundle", unexpected)
    monkeypatch.setattr("simweave.plan_bundle_cli.bounded_read", unexpected)
    path = tmp_path / "private-record.json"
    raw = json.dumps({"schema_version": 1, "error": "verification_failed", "stage": stage})
    # Whitespace is part of the input limit, including its inclusive boundary.
    raw = raw.encode().ljust(MAX_DIAGNOSTIC_BYTES, b" ")
    path.write_bytes(raw)
    assert main(["sweep-bundle-diagnostic-check", str(path)]) == 0
    captured = capsys.readouterr()
    assert not captured.err
    assert json.loads(captured.out) == {
        "schema_version": 1,
        "valid": True,
        "interpretation": "verification_diagnostic_validity_only",
    }
    assert path.read_bytes() == raw


@pytest.mark.parametrize(
    "raw",
    [
        b"{}",
        b"[]",
        b"\xff",
        b" " * (MAX_DIAGNOSTIC_BYTES + 1),
        b'{"schema_version":1,"error":"verification_failed","stage":"private-value"}',
        b'{"schema_version":true,"error":"verification_failed","stage":"html"}',
        b'{"schema_version":1,"error":"verification_failed","stage":"html","private":1}',
        b'{"schema_version":1,"error":"verification_failed","stage":"html","st\\u0061ge":"csv"}',
        b'{"schema_version":1,"error":"verification_failed","stage":"html"} {}',
    ],
)
def test_invalid_diagnostic_is_sanitized(raw, tmp_path, capsys):
    path = tmp_path / "private-record.json"
    path.write_bytes(raw)
    assert main(["sweep-bundle-diagnostic-check", str(path)]) == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert captured.err and "private" not in captured.err
    assert path.read_bytes() == raw


def test_missing_directory_and_link_rejected(tmp_path, capsys):
    for path in (tmp_path, tmp_path / "private-missing"):
        assert main(["sweep-bundle-diagnostic-check", str(path)]) == 2
        captured = capsys.readouterr()
        assert not captured.out and "private" not in captured.err
    target = tmp_path / "record.json"
    target.write_text('{"schema_version":1,"error":"verification_failed","stage":"html"}')
    link = tmp_path / "private-link"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symlink creation unavailable")
    assert main(["sweep-bundle-diagnostic-check", str(link)]) == 2
    assert not capsys.readouterr().out


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="POSIX FIFO required")
def test_fifo_rejected_before_open(tmp_path, capsys):
    path = tmp_path / "pipe"
    os.mkfifo(path)
    assert main(["sweep-bundle-diagnostic-check", str(path)]) == 2
    assert not capsys.readouterr().out
