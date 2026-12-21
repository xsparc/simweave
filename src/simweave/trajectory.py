"""Locate controller divergence in every verified telemetry sample."""

import math
from pathlib import Path

from simweave.bundles import read_positions
from simweave.suites import review


def separation(baseline: list[float], candidate: list[float], tolerance: float) -> dict:
    if not math.isfinite(tolerance) or tolerance < 0 or not baseline:
        raise ValueError("expected a finite nonnegative tolerance and a nonempty trace")
    first = None
    peak = 0.0
    longest_start = None
    peak_step = longest = consecutive = count = 0
    for step, (a, b) in enumerate(zip(baseline, candidate, strict=True)):
        distance = abs(a - b)
        if distance > peak:
            peak, peak_step = distance, step
        if distance > tolerance:
            if first is None:
                first = step
            count += 1
            consecutive += 1
            if consecutive > longest:
                longest = consecutive
                longest_start = step + 1 - consecutive
        else:
            consecutive = 0
    return {
        "samples": len(baseline),
        "peak": peak,
        "peak_step": peak_step,
        "first_exceeded_step": first,
        "exceeded_samples": count,
        "longest_run_samples": longest,
        "longest_run_start_step": longest_start,
        "longest_run_recovery_step": (
            longest_start + longest
            if longest_start is not None and longest_start + longest < len(baseline)
            else None
        ),
    }


def trajectory_diff(path: Path, tolerance: float, min_run: int = 1) -> tuple[dict, int]:
    if type(min_run) is not int or min_run < 1:
        raise ValueError("expected a positive consecutive sample count")
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("invalid position tolerance")
    report, tracks = read_positions(path)
    pairs = []
    code = 0
    for pair in review(report).pairs:
        left, right = pair.baseline_id, pair.candidate_id
        stats = None
        if pair.comparison is None:
            code = 2
        else:
            stats = separation(tracks[left], tracks[right], tolerance)
            if min_run > stats["samples"]:
                raise ValueError("minimum run exceeds the available samples")
            if stats["longest_run_samples"] >= min_run and code == 0:
                code = 1
        pairs.append(
            {"baseline": left, "candidate": right, "error": pair.error, "separation": stats}
        )
    return {
        "suite_digest": report.suite_digest,
        "tolerance": tolerance,
        "min_run": min_run,
        "pairs": pairs,
    }, code
