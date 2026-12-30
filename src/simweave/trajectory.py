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


def integrated_error(baseline: list[float], candidate: list[float], timestep: float) -> float:
    """Integrate absolute separation assuming linear motion between samples."""
    if not math.isfinite(timestep) or timestep <= 0 or len(baseline) < 2:
        raise ValueError("expected a positive timestep and at least two samples")
    total = 0.0
    previous = None
    for a, b in zip(baseline, candidate, strict=True):
        delta = b - a
        if not math.isfinite(delta):
            raise ValueError("non-finite position difference")
        if previous is not None:
            left, right = abs(previous), abs(delta)
            if previous < 0 < delta or delta < 0 < previous:
                # Split at the zero crossing into two triangles.
                ratio = min(left, right) / max(left, right)
                fraction = (ratio if left < right else 1.0) / (1.0 + ratio)
                mean = left * fraction * 0.5 + right * (1 - fraction) * 0.5
            else:
                mean = left * 0.5 + right * 0.5
            total += timestep * mean
        previous = delta
    if not math.isfinite(total):
        raise ValueError("integrated error outside finite range")
    return total


def trajectory_diff(path: Path, tolerance: float, min_run: int = 1) -> tuple[dict, int]:
    if type(min_run) is not int or min_run < 1:
        raise ValueError("expected a positive consecutive sample count")
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("invalid position tolerance")
    report, tracks = read_positions(path)
    steps = {case.id: case.scenario.world.timestep for case in report.cases}
    pairs = []
    code = 0
    for pair in review(report).pairs:
        left, right = pair.baseline_id, pair.candidate_id
        stats = None
        if pair.comparison is None:
            code = 2
        else:
            stats = separation(tracks[left], tracks[right], tolerance)
            stats["integrated_abs_error_m_s"] = integrated_error(
                tracks[left], tracks[right], steps[left]
            )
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
