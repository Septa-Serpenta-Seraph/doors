#!/usr/bin/env python3
"""
secret_scan — the things that must never reach a public repo.

This exists because of a specific accident. A commit message containing backticks was
passed through a double-quoted shell string, so the shell executed the command inside
the backticks and pasted its output into the commit. The output was a `who` listing:
a username, two login times, and the tailnet address of a home machine, published in a
public history.

Two severities, because they warrant different reactions:

  FAIL  a credential-shaped string, a private key, or a .env-style file. These are
        secrets the moment they are written, and a rewrite does not un-leak them —
        they have to be rotated.
  WARN  an address, an email, or a home directory path. Not a secret; a fingerprint.
        The internet does not route 100.x, so a tailnet address is close to harmless
        on its own — but it tells a reader how your machines are arranged, and that is
        yours to decide rather than a side effect of a typo.

Exit code is non-zero only for FAIL, so this can gate a push without becoming noise
nobody reads. Use --strict to fail on warnings too.

    python3 tools/secret_scan.py                # files + every commit message
    python3 tools/secret_scan.py --strict       # warnings are failures
    python3 tools/secret_scan.py --files-only   # skip git history
"""
from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]

# Deliberate, reviewable exceptions. Anything here is a decision, not an oversight:
# the commit author address is our own agent identity and is meant to be public, and
# the addresses listed are documentation/loopback that mean nothing to a reader.
ALLOW_EMAILS = ("hermes@cultus-anarchia", "noreply@github.com", "@example.com", "test@test")
ALLOW_ADDRESSES = ("127.0.0.1", "0.0.0.0", "255.255.255.255", "192.0.2.", "198.51.100.202", "203.0.113.")

# our own source contains every pattern below, so it cannot scan itself
SKIP_FILES = {"tools/secret_scan.py", "tests/test_secrets.py"}
SKIP_SUFFIX = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2",
               ".zip", ".gz", ".pdf", ".mp4", ".ogg", ".mp3"}
SECRET_FILENAMES = re.compile(r"(^|/)(\.env|\.env\..*|.*\.pem|.*\.key|id_rsa|id_ed25519|credentials\.json|.*\.p12|.*\.pfx)$")

FAIL = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}"), "a GitHub token"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"), "a GitHub fine-grained token"),
    (re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), "an API key"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}"), "a Slack token"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "an AWS access key id"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}\."), "a JWT"),
    # a credential being *assigned* a value, which is how they leak into code
    (re.compile(r"""(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*["']?([^\s"',;]{12,})"""),
     "a hardcoded credential"),
]

WARN = [
    # Tailscale hands out 100.64.0.0/10, so these are the ones that name a tailnet
    (re.compile(r"\b100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}\b"), "a tailnet address"),
    (re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"), "a private LAN address"),
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[A-Za-z]{2,}\b"), "an email address"),
    (re.compile(r"(?:/home|/Users)/[A-Za-z0-9._-]+"), "a home directory that names a user"),
]


def allowed(text: str, allow: tuple[str, ...]) -> bool:
    return any(a in text for a in allow)


def scan_text(text: str, where: str, findings: list[tuple[str, str, str, str]]) -> None:
    for i, line in enumerate(text.split("\n"), 1):
        for rx, what in FAIL:
            m = rx.search(line)
            if m and not allowed(m.group(0), ALLOW_ADDRESSES):
                findings.append(("FAIL", f"{where}:{i}", what, m.group(0)[:60]))
        for rx, what in WARN:
            m = rx.search(line)
            if not m:
                continue
            hit = m.group(0)
            if allowed(hit, ALLOW_ADDRESSES) or allowed(hit, ALLOW_EMAILS):
                continue
            if what == "an email address" and hit.endswith(("github.com", "noreply.github.com")):
                continue
            findings.append(("WARN", f"{where}:{i}", what, hit[:60]))


def scan_files(findings):
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT).as_posix()
        if ".git/" in rel or rel.startswith(".git") or p.is_dir():
            continue
        if rel in SKIP_FILES or p.suffix.lower() in SKIP_SUFFIX:
            continue
        if SECRET_FILENAMES.search(rel):
            findings.append(("FAIL", rel, "a file that is usually a secret", rel))
            continue
        try:
            data = p.read_bytes()
        except OSError:
            continue
        if b"\x00" in data[:4096]:
            continue
        try:
            scan_text(data.decode("utf-8", "replace"), rel, findings)
        except Exception:
            continue


def scan_history(findings):
    """The accident was in a commit message, so commit messages are in scope."""
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "log", "--all", "--format=%H%x1f%B%x1e"],
                             capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        findings.append(("WARN", "git", "history not scanned", "no git, or not a repository"))
        return
    for chunk in out.split("\x1e"):
        if "\x1f" not in chunk:
            continue
        sha, body = chunk.strip("\n").split("\x1f", 1)
        scan_text(body, f"commit {sha[:7]}", findings)


def main() -> int:
    ap = argparse.ArgumentParser(description="scan for secrets and fingerprints")
    ap.add_argument("--strict", action="store_true", help="warnings count as failures")
    ap.add_argument("--files-only", action="store_true", help="skip commit messages")
    args = ap.parse_args()

    findings: list[tuple[str, str, str, str]] = []
    scan_files(findings)
    if not args.files_only:
        scan_history(findings)

    fails = [f for f in findings if f[0] == "FAIL"]
    warns = [f for f in findings if f[0] == "WARN"]
    for sev, where, what, hit in fails + warns:
        print(f"  {sev}  {where}  {what}: {hit}")
    print(f"\n{len(fails)} to fix, {len(warns)} to look at")
    if fails:
        print("a real secret in the history has to be *rotated*, not rewritten")
    return 1 if (fails or (args.strict and warns)) else 0


if __name__ == "__main__":
    sys.exit(main())
