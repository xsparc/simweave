# Verification scope

Successful responses from the bundle, source, and export verification commands
include two booleans:

- source_checked: independent before/after plans were supplied and matched.
- identity_checked: a supplied digest or retained identity record matched.

Standalone verification reports both false. Source verification always reports
source_checked true after success; HTML/CSV checks report it only with a complete
source pair. A valid replacement bundle with its own matching identity can report
identity_checked true and source_checked false. Original independent sources still
reject that replacement. Any failure returns the existing sanitized error with no
successful verification response. No input is modified and no simulation runs.

The schema_version, verified and interpretation fields remain unchanged. These
booleans describe checks actually completed, not authenticity or attestation.
PR #43 merged during implementation; this milestone now builds on its squash commit on main.

## Response contract

`simweave sweep-bundle-verification-schema` prints the same version 1 JSON
Schema as [the checked-in schema](../schemas/bundle-verification-response.schema.json).
Every verification command uses the same response fields and meanings.

Python callers can pass their verification response bytes to
`simweave.verification_response.read_bundle_verification_response`. The reader
rejects unknown or missing fields, duplicate keys, unsupported versions, incorrect
types, and claims beyond local source consistency. It accepts at most 4 KiB;
callers reading an arbitrary stream should also bound that read to 4 KiB plus one
byte to detect over-limit input. JSON Schema describes the JSON data model; the
Python reader additionally checks the encoded byte limit, duplicate keys, and
the exact integer representation of the version. A parsed response is not proof
that the stated checks ran. For independent evidence, rerun the verifier against
separately retained inputs or a separately trusted identity.

### Validate a saved response without Python

Run `simweave sweep-bundle-verification-check response.json` to check the
format offline. The command reads at most 4 KiB plus one byte and does not
modify the file, access a simulator, or inspect any referenced artifacts.
On exit 0 it prints a fixed JSON receipt with `valid: true` and
`interpretation: "verification_response_validity_only"`. The receipt never
repeats the response's verification flags or grants them authority. Bad input
exits 2 with a sanitized diagnostic and no success receipt. To verify artifacts
or establish evidence scope, run the applicable verification command against
independently retained evidence.

### Review claims across saved responses

```sh
simweave sweep-bundle-verification-review baseline.json candidate.json \
  --require-source-claim --require-identity-claim
```

The command accepts 1–32 explicitly named regular files and validates each
against the existing closed response reader. It reports only four aggregate
counts: neither claim, source only, identity only, and both. Repeated arguments
count as separate review inputs, not separate evidence. It reads no artifacts
named by a response, discovers no files, and does not execute verification.

The optional flags require the corresponding claims in every valid response.
Exit 0 means the requested claim policy passes; exit 1 means all responses were
well-formed but at least one lacked a required claim. Both exits emit an aggregate
with `interpretation: "saved_response_claims_only"`. Exit 2 means invalid input
and emits no aggregate. The report never includes filenames or raw responses.
Neither a well-formed claim nor a passing policy establishes independent
evidence; rerun verification against separately retained inputs for that.

### Export failure diagnostics

`simweave sweep-bundle-diagnostic-schema` prints the closed version 1
[diagnostic schema](../schemas/bundle-verification-diagnostic.schema.json).
Use `--diagnostics` on `sweep-bundle-verify-html`, `sweep-bundle-verify-csv`,
or `sweep-bundle-verify-exports`. On exit 2 the command emits only the first
failed verification stage on stderr: `bundle`, `identity`, `sources`, `html`,
or `csv`. That stage includes errors reading the corresponding input; it is
not a root-cause classification. Successful output and CLI argument errors
are unchanged.

### Locating failed requirements

Each saved response must satisfy every requested claim on its own. On exit 1,
`missing_claim_positions` maps each unmet requirement (`source` or `identity`)
to one-based positions in the response arguments. Repeating an argument counts
again. For a source-only result followed by an identity-only result, requiring
both yields `{"source":[2],"identity":[1]}`. Use the positions to select inputs
for a fresh verification. The review prints no filenames or claim contents.
Successful reviews omit the field. Invalid inputs still yield no partial review.
