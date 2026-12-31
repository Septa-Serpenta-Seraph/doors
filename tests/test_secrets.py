#!/usr/bin/env python3
"""
No secrets in this repo, and no fingerprints nobody chose.

Runs tools/secret_scan.py over the working tree *and* every commit message, and fails
if it finds a credential-shaped string or a file that is usually a secret. Warnings do
not fail: a tailnet address, an email or a home path is a decision someone made, and the
point is that it gets *seen* rather than forbidden. Those are printed every run so they
stay in view.

Commit messages are in scope on purpose. The accident this guards against was not a
password in a file — it was a shell substitution pasting a `who` listing into a commit
message, where it went public. Code review does not look at those.

    python3 tests/test_secrets.py        # exits non-zero if anything FAILs
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.secret_scan import scan_files, scan_history  # noqa: E402

findings: list[tuple[str, str, str, str]] = []
scan_files(findings)
scan_history(findings)

fails = [f for f in findings if f[0] == "FAIL"]
warns = [f for f in findings if f[0] == "WARN"]

for _sev, where, what, hit in fails:
    print(f"  FAIL  {where}  {what}: {hit}")
for _sev, where, what, hit in warns:
    print(f"  warn  {where}  {what}: {hit}")

print(f"  {'PASS' if not fails else 'FAIL'}  no secrets in the working tree or the commit history"
      f"   [{len(warns)} fingerprint(s) to look at, listed above]")

if fails:
    print("\na secret that has been pushed has to be rotated, not rewritten.")

sys.exit(1 if fails else 0)
