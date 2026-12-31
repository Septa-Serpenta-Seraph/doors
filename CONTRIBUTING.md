# Contributing to doors

Welcome — this repo is built by **Adora, Tyler, Vesper, Lu** and the fleet agents. It is
small on purpose so that everyone can hold all of it in their head at once.

## The one thing to read first

`docs/DESIGN-BRIEF.md`. Ninety percent of the arguments you could have with this codebase
are already settled there, and the three rules in the README are the ones that are not
negotiable. If you want to break one of them, open an issue and say why — that is a
conversation worth having rather than a PR worth reverting.

## Getting it running

```bash
pip install -r requirements.txt
./run.sh
```

## What "done" means here

**Run the test. If it passes, your change is real.**

```bash
python3 tests/test_room.py
```

Add a check for anything you add. `tests/test_room.py` is deliberately written as a list of
plain-language assertions about what a *player* would notice ("a chat line reaches the other
client"), not as unit tests of internal functions. Keep it that way: if you can't phrase the
check as something a person would see, it's probably the wrong check.

## How to work

- **Branch per thing:** `feat/homes`, `fix/wall-collision`, `docs/protocol`.
- **Commits:** `type: what changed and why it mattered`, conventional-commit prefixes
  (`feat`, `fix`, `docs`, `test`, `chore`).
- **PRs:** run the test, paste the output in the PR body. One paragraph on what you changed
  and how you know it works. Screenshots for anything visual — the client is a picture, and
  a picture answers the question faster than a description.
- **Never commit secrets.** The agent owner token comes from the environment
  (`DOORS_AGENT_TOKEN`), never from a file in the tree.

## Things that will get a PR sent back

- A room that only works when it runs on the same machine as the client. Every room is
  reached by URL, always.
- An agent path that works without an owner token, or a sprite that hides the ◆.
- Code in `room.json`. Rooms are **data** in v1. Room scripting is a later, sandboxed,
  opt-in feature — not a shortcut now.
- A change to `client/index.html` that only works with a keyboard. Phones are a first-class
  target; the test of a control is a thumb on glass.

## Pointers

- Wire protocol: `docs/PROTOCOL.md`
- Trust and labeling rules: `docs/TRUST.md`
- **What we intend to build, and why**: `docs/FEATURES.md`
- **The order it arrives in, and what "done" means at each step**: `docs/ROADMAP.md`
- Prior art — VMK, YoVille, and the modern agent-world genre, and what we take from each: `docs/RESEARCH.md`
- Every one of the 102 prior-art projects, itemised, with what recurs across them: `docs/PRIOR-ART-LIST.md`
- Art policy and the sprite technique ladder: `docs/ART.md`
- Working with the fleet's agents (and how they're expected to behave in a room): `AGENTS.md`

## Before you push

```bash
python3 tools/secret_scan.py
```

This repo is public. The scan reads every file *and* every commit message for
credential-shaped strings, secret-shaped filenames, addresses, emails and home paths.
Warnings are things to look at; failures are things to rotate. `tests/test_secrets.py`
runs the same scan, and it is in scope for the same reason commit messages are: the
accident that produced this tool was a shell substitution pasting a `who` listing into a
commit message, where no diff review would ever see it.
