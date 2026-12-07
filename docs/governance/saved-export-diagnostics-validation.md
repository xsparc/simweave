# Validate saved export diagnostics: validation

Date: 2026-12-08. Baseline: `f01eb5933d36433a0e89421cb8f0b7229c9c9c16`.

Windows / Python 3.12: 529 tests passed, 12 skipped. Focused diagnostic tests: 24 passed, 2 platform skips. Ruff lint and format passed. The first sandboxed full run failed because hard-link operations were denied; the complete rerun with the required filesystem access passed. Optional ROS/Gazebo, PostgreSQL/S3 and platform-only checks remain unexecuted where skipped. Existing Starlette deprecation warning remains.

The implementation/test snapshot digest below binds local results; the PR head
binds the final documentation and code. Independent review and hosted checks are
reported separately and are not implied by local verification.

Scope: All five stages round-trip; oversized, duplicate, unknown, unsupported, malformed and nonregular inputs fail without input echo. Input bytes remain unchanged. The command never invokes bundle readers or verification.

Limitations: A valid record does not establish that the recorded failure occurred. No source, identity, export or simulator verification occurs. The checker uses available no-follow/nonblocking flags and checks the opened file; parent-directory replacement and hostile concurrent mutation are outside the stable operator-controlled-directory boundary.

Snapshot SHA-256: `9686ff47fa6e496ad4f7ee9afe136590754229253f86b083f172fa5cd0a05ecd`.
Method: sorted relative filenames and canonical LF bytes, each terminated with NUL.
Only platform line endings differ from the local test inputs.
Files: `pyproject.toml`, `src/simweave/plan_bundle_cli.py`, `src/simweave/verification_diagnostic.py`, `tests/test_diagnostic_check.py`, `tests/test_verification_diagnostic.py`, `uv.lock`.

Static governance and the strict gate dated 2026-12-08 passed.

Wheel and sdist builds using the offline cached build backend passed; installing
the built wheel into an isolated target and exercising its new CLI commands passed.
The initial non-isolated build lacked Hatchling; the isolated offline build resolved it.
