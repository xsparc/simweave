import json
import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from simweave.api import create_app
from simweave.cli import main
from simweave.comparison import RunSummary, compare, preview
from simweave.config import Settings
from simweave.contracts import Scenario
from simweave.engine import execute
from simweave.suites import Suite, SuiteReport, execute_suite, review
from simweave.worker import work_once


def contract(**overrides):
    return Suite.model_validate(
        {
            "name": "Recovery",
            "scenarios": [{"name": "Cart"}],
            "adapters": ["reference"],
            "seeds": [1, 2],
            "baseline": {},
            "candidate": {},
            "regression_gates": [{"metric": "rmse", "max_increase": 0.02}],
            **overrides,
        }
    )


def summary(data=None):
    scenario = Scenario.model_validate(data or {})
    samples = []
    result = execute(scenario, samples.append)
    return RunSummary(scenario=scenario, result=result, trajectory=preview(scenario, samples))


@pytest.mark.parametrize(
    "change",
    [
        {"schema_version": True},
        {"name": "Invalid\u0000XML"},
        {"unknown": 1},
        {"seeds": [1, 1]},
        {"seeds": [True]},
        {"adapters": ["reference", "reference"]},
        {"adapters": ["shell"]},
        {"scenarios": [{"name": "same"}, {"name": "same"}]},
        {"candidate": {"target": 2.0}},
        {"regression_gates": [{"metric": "rmse", "max_increase": -1.0}]},
        {"regression_gates": [{"metric": "rmse", "max_increase": 0.1}] * 2},
        {"adapters": ["reference", "mujoco", "gazebo"], "seeds": list(range(11))},
        {"scenarios": [{"world": {"steps": 20000}}], "seeds": list(range(6))},
        {"scenarios": [{"world": {"timestep": 0.00100000001}}], "adapters": ["gazebo"]},
    ],
)
def test_suite_rejects_invalid_or_unbounded_work(change):
    with pytest.raises(ValidationError):
        contract(**change)


def test_matrix_expansion_and_seed_controller_overrides():
    suite = contract(adapters=["reference", "mujoco"], seeds=list(range(10)))
    cases = list(suite.expand())
    assert len(cases) == 40
    assert len({identifier for identifier, _, _ in cases}) == 40
    assert [(role, s.seed, s.adapter) for _, role, s in cases[:4]] == [
        ("baseline", 0, "reference"),
        ("candidate", 0, "reference"),
        ("baseline", 1, "reference"),
        ("candidate", 1, "reference"),
    ]


def test_select_pair_preserves_expanded_inputs_and_gates():
    suite = contract(scenarios=[{"name": "A"}, {"name": "B"}], adapters=["mujoco", "reference"])
    full = list(suite.expand())
    for index, (case_id, _, _) in enumerate(full):
        pair, ids = suite.select_pair(case_id)
        start = index - index % 2
        assert ids == [row[0] for row in full[start : start + 2]]
        assert [row[1:] for row in pair.expand()] == [row[1:] for row in full[start : start + 2]]
        assert pair.regression_gates == suite.regression_gates


def test_cli_reruns_one_pair_with_source_identity_and_original_failure(tmp_path):
    suite = contract(candidate={"kp": 0.0, "kd": 0.0})
    source, out = tmp_path / "suite.json", tmp_path / "rerun"
    source.write_text(suite.model_dump_json())
    args = ["suite", str(source), "--output", str(out), "--pair"]
    assert main([*args, "case-0999"]) == 2
    assert not out.exists()
    assert main([*args, "case-0003"]) == 1
    report = SuiteReport.model_validate_json((out / "report.json").read_bytes())
    assert [c.scenario.seed for c in report.cases] == [2, 2]
    assert len(review(report).pairs) == 1
    assert json.loads((out / "pair-source.json").read_text()) == {
        "source_suite_digest": suite.digest(),
        "source_case_ids": ["case-0002", "case-0003"],
        "selected_suite_digest": report.suite_digest,
    }
    assert main([*args, "case-0003"]) == 2


@pytest.mark.parametrize("candidate,expected", [({}, 0), ({"kp": 0.0, "kd": 0.0}, 1)])
def test_cli_reports_replay_and_junit_with_real_gate_failure(tmp_path, candidate, expected):
    suite = contract(candidate=candidate)
    source, output = tmp_path / "suite.json", tmp_path / "results"
    source.write_text(suite.model_dump_json())
    assert main(["suite", str(source), "--output", str(output)]) == expected
    report = SuiteReport.model_validate_json((output / "report.json").read_bytes())
    result = review(report)
    assert result.exit_code == expected
    assert len(result.pairs) == 2
    assert len(result.pairs[0].comparison.baseline.trajectory) == 101
    assert result.pairs[0].comparison.newly_failing_gates == ([0] if expected else [])
    assert main(["replay", str(output / "case-0000")]) == 0
    assert main(["replay", str(output / "case-0001")]) == expected
    xml = ET.parse(output / "junit.xml").getroot()
    assert int(xml.get("tests")) == 6  # Four runs and two regression checks.
    assert int(xml.get("failures")) == (4 if expected else 0)
    assert xml.get("errors") == "0"
    assert main(["suite", str(source), "--output", str(output)]) == 2


@pytest.mark.parametrize(
    "failure,category", [(ImportError, "adapter_unavailable"), (OSError, "execution_failed")]
)
def test_execution_errors_continue_and_are_not_skipped(tmp_path, monkeypatch, failure, category):
    real_execute = execute

    def sometimes(scenario, sink):
        if scenario.seed == 1:
            raise failure("private synthetic diagnostic")
        return real_execute(scenario, sink)

    monkeypatch.setattr("simweave.suites.execute", sometimes)
    report = execute_suite(contract(), tmp_path / "out")
    assert review(report).exit_code == 2
    assert [c.error for c in report.cases] == [category] * 2 + [None] * 2
    assert "private" not in report.model_dump_json()
    assert main(["trajectory-diff", str(tmp_path / "out/evidence.zip"), "--tolerance", "0"]) == 2
    root = ET.parse(tmp_path / "out/junit.xml").getroot()
    assert root.get("errors") == "2"


def test_baseline_failure_alone_fails_the_suite(tmp_path):
    report = execute_suite(contract(baseline={"kp": 0.0, "kd": 0.0}), tmp_path / "out")
    pair = review(report).pairs[0].comparison
    assert not pair.passed
    assert pair.candidate.result.passed
    assert "Baseline" in pair.warnings[0]


@pytest.mark.parametrize(
    "change",
    [
        {"seed": 99},
        {"world": {"steps": 599}},
        {"robot": {"mass": 2.0}},
        {"sensors": {"position_noise_std": 0.1}},
        {"controller": {"target": 2.0}},
        {"gates": [{"metric": "rmse", "threshold": 1.0}]},
    ],
)
def test_confounded_pairs_are_rejected(change):
    with pytest.raises(ValueError, match="matching inputs"):
        compare(summary(), summary(change))


def test_metric_delta_and_runtime_warning():
    a, b = summary(), summary({"controller": {"kp": 0.0}})
    b = b.model_copy(update={"result": b.result.model_copy(update={"engine_version": "other"})})
    data = compare(a, b)
    delta = next(m for m in data.metrics if m.metric == "final_error")
    assert delta.delta == b.result.metrics["final_error"] - a.result.metrics["final_error"]
    assert "Runtime versions differ" in data.warnings[0]


@pytest.mark.parametrize(
    "field",
    ["suite_digest", "case_count", "case_order", "metrics", "gates", "trajectory", "version"],
)
def test_imported_reports_reject_inconsistent_data(tmp_path, field):
    data = execute_suite(contract(seeds=[1]), tmp_path / "out").model_dump()
    if field == "suite_digest":
        data["suite_digest"] = "0" * 64
    if field == "case_count":
        data["cases"].pop()
    if field == "case_order":
        data["cases"].reverse()
    if field == "metrics":
        data["cases"][0]["summary"]["result"]["metrics"] = {}
    if field == "gates":
        data["cases"][0]["summary"]["result"]["gates"][0]["value"] = 1.0
    if field == "trajectory":
        data["cases"][0]["summary"]["trajectory"].pop()
    if field == "version":
        data["schema_version"] = True
    with pytest.raises(ValueError):
        SuiteReport.model_validate(data)


def test_authenticated_comparison_and_report_import(tmp_path):
    token, other = "a" * 40, "b" * 40
    auth = {"Authorization": f"Bearer {token}"}
    app = create_app(Settings(tmp_path / "db", {token: "alpha", other: "beta"}))
    with TestClient(app) as client:
        ids = []
        for controller in ({}, {"kp": 0.0, "kd": 0.0}):
            ids.append(
                client.post("/api/v1/runs", json={"controller": controller}, headers=auth).json()[
                    "id"
                ]
            )
        url = f"/api/v1/comparisons?baseline={ids[0]}&candidate={ids[1]}"
        assert client.get(url).status_code == 401
        assert client.get(url, headers=auth).status_code == 409
        assert work_once(app.state.store) and work_once(app.state.store)
        data = client.get(url, headers=auth)
        assert data.status_code == 200, data.text
        assert data.json()["newly_failing_gates"] == [0]
        assert len(data.json()["baseline"]["trajectory"]) == 101
        beta = {"Authorization": f"Bearer {other}"}
        assert client.get(url, headers=beta).status_code == 404
        beta_id = client.post("/api/v1/runs", json={}, headers=beta).json()["id"]
        assert client.get(url.replace(ids[1], beta_id), headers=auth).status_code == 404
        report = execute_suite(contract(), tmp_path / "out")
        endpoint = "/api/v1/suite-reports/compare"
        assert client.post(endpoint, json=report.model_dump()).status_code == 401
        imported = client.post(endpoint, json=report.model_dump(), headers=auth)
        assert imported.status_code == 200, imported.text
        assert imported.json()["exit_code"] == 0
        assert len(app.state.store.list("alpha")) == 2  # Import creates no runs.
        assert (
            client.post(endpoint, content="x" * (4 * 1024 * 1024 + 1), headers=auth).status_code
            == 413
        )
        with app.state.store.connect() as db:
            db.execute("DELETE FROM samples WHERE run_id=? AND step=2", (ids[0],))
        assert client.get(url, headers=auth).status_code == 409


def test_suite_schema_command(capsys):
    assert main(["suite-schema"]) == 0
    schema = json.loads(capsys.readouterr().out)
    assert schema["additionalProperties"] is False


def test_separation_edges_and_earliest_ties():
    from simweave.trajectory import separation

    assert separation([0.0] * 6, [1, -2, 1, 2, -2, 0], 1) == {
        "samples": 6,
        "peak": 2,
        "peak_step": 1,
        "first_exceeded_step": 1,
        "exceeded_samples": 3,
        "longest_run_samples": 2,
        "longest_run_start_step": 3,
        "longest_run_recovery_step": 5,
    }
    with pytest.raises(ValueError):
        separation([0], [0, 1], 0)


@pytest.mark.parametrize("changed", [False, True])
def test_full_resolution_bundle_diff(tmp_path, capsys, changed):
    suite = contract(candidate={"kp": 0.0, "kd": 0.0} if changed else {})
    report = execute_suite(suite, tmp_path / "out")
    evidence = tmp_path / "out/evidence.zip"
    args = ["trajectory-diff", str(evidence), "--tolerance"]
    assert main([*args, "0"]) == int(changed)
    data = json.loads(capsys.readouterr().out)
    assert len(data["pairs"]) == 2
    stats = data["pairs"][0]["separation"]
    assert stats["samples"] == report.cases[0].scenario.world.steps + 1 > 101
    assert stats["first_exceeded_step"] == (1 if changed else None)
    assert (stats["peak"] > 0) == changed
    assert (stats["integrated_abs_error_m_s"] > 0) == changed
    if changed:
        assert stats["longest_run_start_step"] >= 1
    else:
        assert stats["longest_run_start_step"] is None
        assert stats["longest_run_recovery_step"] is None
    assert data["min_run"] == 1
    if changed:
        length = stats["longest_run_samples"]
        assert main([*args, "0", "--min-run", str(length)]) == 1
        assert json.loads(capsys.readouterr().out)["min_run"] == length
    for bad_run in (0, -1, stats["samples"] + 1):
        assert main([*args, "0", "--min-run", str(bad_run)]) == 2
        assert not capsys.readouterr().out
    for invalid in ("nan", "inf", "-1"):
        assert main([*args, invalid]) == 2
    evidence.write_bytes(evidence.read_bytes()[:-1])
    assert main([*args, "1"]) == 2
    assert not capsys.readouterr().out


def test_longest_excursion_against_all_short_binary_tracks():
    from itertools import product

    from simweave.trajectory import separation

    for track in product([1.0, 2.0], repeat=8):
        # Brute force all contiguous windows. Equality counts as recovery.
        windows = [
            (start, end)
            for start in range(8)
            for end in range(start + 1, 9)
            if min(track[start:end]) > 1
        ]
        stats = separation([0.0] * 8, list(track), 1.0)
        if windows:
            left, right = max(windows, key=lambda pair: pair[1] - pair[0])
            assert stats["longest_run_samples"] == right - left
            assert stats["longest_run_start_step"] == left
            assert stats["longest_run_recovery_step"] == (right if right < 8 else None)
        else:
            assert stats["longest_run_samples"] == 0
            assert stats["longest_run_start_step"] is None
            assert stats["longest_run_recovery_step"] is None


def test_sustained_drift_gate_keeps_evidence_and_splits_at_equality(tmp_path, monkeypatch):
    from simweave import trajectory

    report = execute_suite(contract(), tmp_path / "out")
    pairs = trajectory.review(report).pairs
    tracks = {}
    for pair in pairs:
        tracks[pair.baseline_id] = [0.0] * 5
        tracks[pair.candidate_id] = [2.0, 1.0, 2.0, 2.0, 1.0]
    monkeypatch.setattr(trajectory, "read_positions", lambda path: (report, tracks))
    isolated, code = trajectory.trajectory_diff(tmp_path, 1.0, 3)
    assert code == 0
    assert isolated["pairs"][0]["separation"]["exceeded_samples"] == 3
    sustained, code = trajectory.trajectory_diff(tmp_path, 1.0, 2)
    assert code == 1
    assert sustained["pairs"] == isolated["pairs"]
    tracks[pairs[-1].candidate_id][-1] = 2.0
    assert trajectory.trajectory_diff(tmp_path, 1.0, 3)[1] == 1


@pytest.mark.parametrize(
    ("track", "area"),
    [([2, 2, 2], 4), ([-2, 2], 1), ([1, -3], 1.25), ([-3, 1], 1.25), ([1, 0, 1], 1)],
)
def test_integrated_cart_error(track, area):
    from simweave.trajectory import integrated_error

    zero = [0.0] * len(track)
    for a, b in [(track, zero), (zero, track)]:
        assert integrated_error(a, b, 0.02) == pytest.approx(area * 0.02)


def test_integral_rejects_incomplete_or_nonfinite_tracks():
    from simweave.trajectory import integrated_error

    for track in ([0], [0, float("nan")], [0, float("inf")]):
        with pytest.raises(ValueError):
            integrated_error([0.0, 0.0], track, 0.01)
    with pytest.raises(ValueError):
        integrated_error([0, 0], [1, 1], 0)
