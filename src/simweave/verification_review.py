"""Read-only, aggregate review of saved bundle verification claims."""

import json
import os
import stat
from pathlib import Path

from simweave.verification_response import (
    MAX_VERIFICATION_RESPONSE_BYTES,
    read_bundle_verification_response,
)

MAX_RESPONSES = 32


def register(commands):
    parser = commands.add_parser(
        "sweep-bundle-verification-review", help="review claims in saved responses offline"
    )
    parser.add_argument("responses", nargs="+", type=Path, metavar="RESPONSE")
    parser.add_argument("--require-source-claim", action="store_true")
    parser.add_argument("--require-identity-claim", action="store_true")


def _read_regular(path):
    # Open non-blocking on POSIX so an explicitly supplied FIFO cannot hang the CLI.
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("verification response is not a regular file")
        with open(fd, "rb", closefd=False) as stream:
            return stream.read(MAX_VERIFICATION_RESPONSE_BYTES + 1)
    finally:
        os.close(fd)


def review(args):
    if not 1 <= len(args.responses) <= MAX_RESPONSES:
        raise ValueError("verification response count exceeds limit")
    counts = {"neither": 0, "source_only": 0, "identity_only": 0, "both": 0}
    misses: dict[str, list[int]] = {}
    for position, path in enumerate(args.responses, start=1):
        response = read_bundle_verification_response(_read_regular(path))
        key = ("neither", "identity_only", "source_only", "both")[
            2 * response.source_checked + response.identity_checked
        ]
        counts[key] += 1
        if args.require_source_claim and not response.source_checked:
            misses.setdefault("source", []).append(position)
        if args.require_identity_claim and not response.identity_checked:
            misses.setdefault("identity", []).append(position)
    print(
        json.dumps(
            {
                "schema_version": 1,
                "response_count": len(args.responses),
                "claimed_scope_counts": counts,
                "require_source_claim": args.require_source_claim,
                "require_identity_claim": args.require_identity_claim,
                "claim_policy_passed": not misses,
                **({"missing_claim_positions": misses} if misses else {}),
                "interpretation": "saved_response_claims_only",
            }
        )
    )
    return 1 if misses else 0
