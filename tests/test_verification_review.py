import json
import os
from pathlib import Path

import pytest

from simweave.cli import main
from simweave.verification_review import MAX_RESPONSES


def saved_response(path, source=False, identity=False):
    path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "verified": True,
                "source_checked": source,
                "identity_checked": identity,
                "interpretation": "local_source_consistency_only",
            }
        ),
        encoding="utf-8",
    )
    return path


def test_offline_review_aggregates_scope_and_does_not_replay(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(
        "simweave.plan_bundle_cli.read_bundle", lambda *a: pytest.fail("verification")
    )
    paths = [
        saved_response(tmp_path / f"private-{i}.json", source, identity)
        for i, (source, identity) in enumerate(
            [(True, True), (False, True), (True, False), (False, False)]
        )
    ]
    snapshot = {path: path.read_bytes() for path in paths}
    command = ["sweep-bundle-verification-review", *map(str, paths)]
    assert main(command) == 0
    first = capsys.readouterr()
    assert not first.err and "private" not in first.out
    assert json.loads(first.out) == {
        "schema_version": 1,
        "response_count": 4,
        "claimed_scope_counts": {"neither": 1, "source_only": 1, "identity_only": 1, "both": 1},
        "require_source_claim": False,
        "require_identity_claim": False,
        "claim_policy_passed": True,
        "interpretation": "saved_response_claims_only",
    }
    assert main([command[0], *map(str, reversed(paths))]) == 0
    assert capsys.readouterr().out == first.out
    assert all(path.read_bytes() == raw for path, raw in snapshot.items())


@pytest.mark.parametrize("flag", ["--require-source-claim", "--require-identity-claim"])
def test_claim_policy_exit_and_shape_only_interpretation(tmp_path, capsys, flag):
    command = ["sweep-bundle-verification-review", flag]
    both = saved_response(tmp_path / "both.json", True, True)
    other = saved_response(
        tmp_path / "other.json",
        source=flag == "--require-identity-claim",
        identity=flag == "--require-source-claim",
    )
    assert main([*command, str(both)]) == 0
    assert json.loads(capsys.readouterr().out)["claim_policy_passed"] is True
    assert main([*command, str(both), str(other)]) == 1
    captured = capsys.readouterr()
    assert not captured.err
    report = json.loads(captured.out)
    assert report["claim_policy_passed"] is False
    assert report["interpretation"] == "saved_response_claims_only"


@pytest.mark.parametrize("kind", ["missing", "oversized", "directory", "duplicate-key", "fifo"])
def test_bad_input_has_no_partial_review_or_private_values(tmp_path, capsys, kind):
    good = saved_response(tmp_path / "good.json", True, True)
    bad = tmp_path / "private-path"
    if kind == "oversized":
        bad.write_bytes(b" " * 4097)
    elif kind == "directory":
        bad.mkdir()
    elif kind == "duplicate-key":
        bad.write_text('{"private-value":0,"private-value":1}', encoding="utf-8")
    elif kind == "fifo":
        if not hasattr(os, "mkfifo"):
            pytest.skip("FIFO is only available on POSIX")
        os.mkfifo(bad)
    assert main(["sweep-bundle-verification-review", str(good), str(bad)]) == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert "private" not in captured.err
    assert str(tmp_path) not in captured.err


def test_review_input_limit(tmp_path, capsys):
    path = saved_response(tmp_path / "response.json")
    command = ["sweep-bundle-verification-review"]
    assert main([*command, *([str(path)] * MAX_RESPONSES)]) == 0
    assert json.loads(capsys.readouterr().out)["response_count"] == MAX_RESPONSES
    assert main([*command, *([str(path)] * (MAX_RESPONSES + 1))]) == 2
    assert capsys.readouterr().out == ""


def test_export_diagnostic_schema_matches_cli_and_closes_stage_enum(tmp_path, capsys):
    assert main(["sweep-bundle-diagnostic-schema"]) == 0
    schema = json.loads(capsys.readouterr().out)
    assert schema == json.loads(
        Path("schemas/bundle-verification-diagnostic.schema.json").read_text()
    )
    assert schema["additionalProperties"] is False
    assert schema["properties"]["stage"]["enum"] == ["bundle", "identity", "sources", "html", "csv"]
    assert (
        main(["sweep-bundle-verify-html", str(tmp_path / "missing"), "ignored", "--diagnostics"])
        == 2
    )
    captured = capsys.readouterr()
    assert not captured.out
    assert json.loads(captured.err) == {
        "schema_version": 1,
        "error": "verification_failed",
        "stage": "bundle",
    }


def test_requirements_cannot_be_combined_across_saved_results(tmp_path, capsys):
    first = saved_response(tmp_path / "private-source", source=True)
    second = saved_response(tmp_path / "private-identity", identity=True)
    neither = saved_response(tmp_path / "private-empty")
    args = ["sweep-bundle-verification-review", *map(str, [first, second, first, neither])]
    assert main([*args, "--require-source-claim", "--require-identity-claim"]) == 1
    captured = capsys.readouterr()
    assert not captured.err and "private" not in captured.out
    assert json.loads(captured.out)["missing_claim_positions"] == {
        "source": [2, 4],
        "identity": [1, 3, 4],
    }
    assert main([*args, "--require-source-claim"]) == 1
    assert json.loads(capsys.readouterr().out)["missing_claim_positions"] == {"source": [2, 4]}
