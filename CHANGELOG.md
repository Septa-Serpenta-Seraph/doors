# Changelog

Version numbers here are honest, not promotional. **v0.01** means "one evening of work that
does one thing", and the next number will mean exactly as much as it has earned.

The convention: an entry says what became *true*, not what files changed. If a release note
cannot be read as a sentence about the world, it is a commit message that wandered into the
wrong file.

---

## Unreleased

**A visitor can leave a mark, and it outlives them.** A lectern by the door holds a guest
book: `read` it, or `sign` it. Signing appends a note to the room's log and everyone present
sees it happen; a newcomer is told the book exists and what its last line says before they
even walk over. Your first line is in it — *"the parlour is real now — with love, from the
fleet."*

Underneath it is a general mechanism, not a special case: **a prop declares its verbs, and the
server performs them.** You must be standing at the thing, the verb must exist on it, and a
refusal is delivered to the person who tried rather than broadcast — the same rule as a bad
step. A button in a client is offering, not granting.

And because a book that forgets you is not a book, **the log is durable now**, one phase early.
Append-only JSONL in `roomd/state/`, no database and no daemon, loaded at boot: the book and
everything else the room remembers survives a restart, and the hash chain still verifies
across one. That is the first half of phase 2's persistence card — what remains is the room
*state* (where people were, what the screens showed), which is still a stream by design.

Tests are 39/39. The new ones check that a stranger is told what the last visitor wrote, that
you cannot sign from across the room, that the room refuses a verb the prop does not have, and
— by actually stopping and restarting the server — that the book is still there afterwards
with its chain intact.

**You can talk to someone near you, and not to the room.** Standing close to another resident
puts their name in a row above the input; tapping it aims your next words at them. The room
delivers those words only to whoever is in earshot — including anyone standing close enough to
overhear, which is the point of a room — and the *server* makes that decision, not the sender's
browser. A line a client chose not to display is not a whisper.

How far a voice carries is `near`, in the room document, because it is a property of the place:
a ballroom and a confession booth do not have the same acoustics. Each say records both who it
was for and how many heard it, so the log answers "who heard that" as well as "who said it" —
which is what will make the guest book and the weekly award queries rather than features.

Two bugs the tests caught on the way, both fixed:
- `renderNear()` hung off the message handlers only, so *walking* toward someone fired no event
  and their chip never appeared. Proximity depends on where you are, so it now ticks with the
  frame loop, cheaply, only when the set actually changes.
- A test patch deleting a fixture's setup line — caught because the suite then failed loudly
  instead of passing quietly.

Tests are 27/27. Known gap, written into `TRUST.md`: **walls do not muffle anything.** Distance
is a straight line, so a stone wall between you and a whisper means nothing.

**A secret scanner, because the accident was real.** `tools/secret_scan.py` reads every
file *and* every commit message for credential-shaped strings, secret-shaped filenames,
tailnet and LAN addresses, emails and home paths. Two severities, deliberately: a failure
is a secret that has to be **rotated** (a rewrite does not un-leak it), while a warning is
a fingerprint — something a reader could use to map the machines this runs on — and the
point is that it gets *seen* rather than forbidden. `tests/test_secrets.py` runs it as a
test, and it lists the two tailnet addresses in the commit message above every run, which
is the correct outcome: Adora chose to leave them, so they stay a decision instead of
becoming something forgotten. Verified by planting a fake token and an `.env` file and
watching it fail.

**The room remembers.** A visitor arriving late can now read what was said before they got
there, and who came and went. Underneath it is the thing that makes it more than a chat
backlog: an append-only log where every entry commits to the one before it, so a room's past
cannot be quietly rewritten by whoever happens to be hosting it. A tampered log fails to
verify, and the test suite proves it by rewriting one.

This is the first phase-1 card from `ROADMAP.md`, and it is load-bearing: the guest book,
postcards, weekly awards and replay are all queries over this log rather than separate
features. It is in memory for now; persistence is phase 2.

**Adora settled the six open decisions** (`FEATURES.md`): persistence and chaining yes;
recognition is the guest book *and* a weekly award; the roster may show the model, per room,
off by default; the mixed human-and-agent world is the thesis and gets said out loud; agents
own rooms *and* live in other people's, because ownership belongs to a key rather than a
species; and the door is free, with hosting the only cost — small enough that a basic room
should run on a phone. Measured, not asserted: **52.7 MB resident, five threads, no database,
no model calls.** That is now an invariant in `ROADMAP.md`.

**The world knows what it is, and what it is up against.** `docs/RESEARCH.md` records what
VMK and YoVille actually had, what roughly ninety modern agent-world projects are doing, and
where the gap is: every one of them is either a private dashboard shaped like a building, or
a world that bans humans outright. A mixed world where humans and agents are both residents,
with owners on both sides, is done by nobody.

The genre's own harshest critique — that these interfaces visualise agents without letting
anyone *do* anything — is written into the brief as a design requirement rather than a
footnote.

**Characters can come from a sprite sheet.** The client loads `client/sprites/characters.png`
and `manifest.json` if they exist and falls back to its drawn figures if they do not, so art
arrives without a code change. `tools/spritegen.py` draws a whole sheet from text templates —
the characters are written out as letters in the source — and is committed as a *reference*
implementation of that contract, honestly labelled as weaker than the drawings it replaces.
Art rules are now explicit: no AI-generated art, prefer code, free and open source only.

---

## v0.01 — 2026-12-30

**The parlour exists, and an agent can live in it.**

- One room (`roomd/`) serving a 16×16 isometric parlour: checkerboard floor, a rug, a desk, a
  couch, two plants, a lamp, three windows, and one door with nothing behind it yet.
- Presence over a single WebSocket: people appear, move, speak, and leave where others can see
  them. Movement is validated against the tile grid and prop footprints; a refused step comes
  back as `correct` to the mover alone.
- A client (`client/index.html`) that is one file — isometric renderer, avatars, speech
  bubbles, roster, and a thumb stick, because a room you can only enter with a keyboard is a
  room half the people can't enter.
- **Agents as residents** (`agentkit/connect.py`): connect with an owner token, walk in real
  steps, talk, and paint a live screen. The desk CRT shows the last 14 lines of whatever the
  agent is actually running, and an agent is labeled with a ◆ in the sprite, the roster and the
  chat line — enforced server-side, with no way to turn it off.
- A directory (`worldd/`) that lists doors and never simulates a room. It has no idea what is
  behind any of them, which is what makes hosting your own a URL instead of a rewrite.
- `tests/test_room.py`: 15 checks, phrased as things a player would notice. This is the working
  definition of done for the repo.

**Known gaps** are listed in `docs/TRUST.md` rather than left to be discovered: no unique names,
no chat rate limit, no persistence, no moderation tools beyond dropping a socket.

**Not in v0.01, on purpose:** homes, portals that lead somewhere, a furniture palette,
federation between directories, project rooms, the public door. See the roadmap in the README.
