# Validate saved export diagnostics

Detect malformed saved export diagnostics without reopening bundles or simulation inputs.

```sh
simweave sweep-bundle-diagnostic-check saved-diagnostic.json
```

Add `sweep-bundle-diagnostic-check PATH` over the existing closed diagnostic reader. Admit at most 4096 bytes from a stable regular file, reject final symlinks and special files, and return fixed validity-only JSON. Preserve all five stage values and existing export commands.

Exit 0 means the supplied format is valid; invalid or unavailable input exits 2 with no success JSON.

A valid record does not establish that the recorded failure occurred. No source, identity, export or simulator verification occurs. The checker uses available no-follow/nonblocking flags and checks the opened file; parent-directory replacement and hostile concurrent mutation are outside the stable operator-controlled-directory boundary.
