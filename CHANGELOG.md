# Changelog

Version numbers here are honest, not promotional. **v0.01** means "one evening of work that
does one thing", and the next number will mean exactly as much as it has earned.

The convention: an entry says what became *true*, not what files changed. If a release note
cannot be read as a sentence about the world, it is a commit message that wandered into the
wrong file.

---

## Unreleased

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
