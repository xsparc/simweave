# Saved verification review reconciliation

Baseline: `a82d8328b01b4ac32245c3e5fc68326892acf234`, observed 2026-12-09.
Main CI was green, but draft #50 conflicted with the merged diagnostic contract.
Completing that existing review workflow avoids an incompatible second schema.

The review command reads up to 32 saved verification responses and returns four
scope counts with optional source/identity claim gates. These are claims, not
fresh verification or authenticated evidence. The command does not run a
simulator or reopen bundle artifacts. Exit 0 passes the claim policy, 1 reports
a missing required claim, and 2 rejects invalid inputs without a partial result.

The reconciled implementation uses the existing `BundleVerificationDiagnostic`
model and `bundle-verification-diagnostic.schema.json`. It registers the schema
command once and preserves the saved diagnostic checker introduced on main.
The redundant model and unmerged alternate schema are removed.

## Verification

Windows/Python 3.12.13, 2026-12-09:

- `python -m pytest --tb=short`: 540 passed, 13 skipped. Skips cover optional
  integration environments and unavailable POSIX file types. The existing
  Starlette/httpx deprecation warning remains.
- `python -m pytest tests/test_verification_review.py tests/test_verification_diagnostic.py tests/test_diagnostic_check.py`:
  33 passed, 3 POSIX-only skips.
- `python -m ruff check .`: passed.
- `python -m ruff format --check .`: 293 files passed.
- `uvx --offline ty@1.3.0 check --python .venv src`: passed.
- `uv build --offline --no-python-downloads --python .venv/Scripts/python.exe`:
  sdist and wheel built.
- Installed-wheel review and diagnostic tests: 19 passed, 1 POSIX-only skip.
- `python scripts/check_governance.py` and
  `python scripts/check_governance.py --as-of 2026-12-09 --strict`: passed.

The existing platform/simulator Actions lanes qualify the published draft.
Local results do not establish ROS, Gazebo, PostgreSQL, S3 or container behavior.
Independent review remains pending.

The December 13 reconciliation keeps trajectory checks independent of offline
review. The CLI regression exercises split claims, repeated arguments and
absent claims together. Positions disclose only order within the input batch.
