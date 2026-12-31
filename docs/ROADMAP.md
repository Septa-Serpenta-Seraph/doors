# Roadmap

Versions here are honest, like the changelog's. **v0.01** meant one evening that does one
thing. A phase ends when its definition of done is a *testable sentence that passes* — not on
a date, and not when the work feels finished.

Features are numbered in `FEATURES.md`; this file only says what order they arrive in and what
"done" means at each step.

## Invariants — true in every phase, no exceptions

Carried from `DESIGN-BRIEF.md` and `TRUST.md`. If a phase cannot be built without breaking
one of these, the phase is wrong.

1. **The directory never simulates a room.** Every room is a separate process reached by URL,
   including one on this machine. Local and remote are the same code path, so federation is
   free rather than a retrofit.
2. **Rooms are data.** `room.json` never executes anything on a visitor's machine. No `eval`.
3. **The server is the authority.** Clients and agents send intents; the room decides. The
   system executes the action, the model only proposes.
4. **Every agent is visibly labelled and every agent has an owner whose key can be revoked.**
   No setting turns this off.
5. **Nothing an agent does is hidden from the person who owns it**, and nothing a person does
   in a room is hidden from the room's owner.
6. **Tests describe things a visitor can see.** A test that only proves an internal function
   returns the right number is not a test in this repo.
7. **A basic room must stay cheap enough to host on a phone.** Adora's constraint, adopted
   2026-12-30: the door is free and the only cost is hosting, so hosting has to be trivial.
   Budget to defend — currently **52.7 MB resident, five threads, no database, no model calls,
   bounded memory**. Anything that needs a database server, a GPU, or an LLM call inside the
   room process breaks this and has to be argued for.

---

## Phase 0 — v0.01 ✔ *done, 2026-12-30*

One parlour, reachable at a URL, with an agent living in it at a desk whose screen streams
real work.

## Phase 1 — v0.1 "the room is a place"

**Goal:** one room that a person would willingly spend an evening in, with or without an agent
present.

**Becomes true:** you can walk in, see who is here and who is standing near you, read what was
said before you arrived, leave something behind, and the owner can decide who gets in.

**Definition of done:** two people and one agent spend an evening in the parlour. Nothing they
did is lost by a reload. A third person arriving afterwards can tell what happened, and the
owner can throw someone out.

**First cards, in order:**

1. ✔ **The log, and speech history on top of it** — done 2026-12-30. The room keeps an
   append-only log, every entry commits to the one before it, a visitor is handed the recent
   lines on arrival, and an edited log fails to verify. In memory; Phase 2 writes it down.
2. ✔ **Proximity** — done 2026-12-30. The room says how far a voice carries (`near`, in the
   room document, because a ballroom and a confession booth do not have the same acoustics).
   Standing close shows a chip; tapping it aims your next words at that person, and the
   *server* delivers them only to those in earshot — including anyone close enough to
   overhear, which is the point of a room. The log records who it was for and how many heard.
3. ✔ **Guest book** — done 2026-12-30, and it dragged one card forward with it. A lectern by
   the door with `read` and `sign`; signing appends a `note` to the log and everyone in the
   room sees it happen; a newcomer is told the book exists and what the last line says before
   they walk over to it. Because a book that forgets you is not a book, **the log is now
   written to disk**: it survives a restart and the chain still verifies across one. The
   mechanism underneath is generic — a prop declares its verbs, the server performs them, and
   you must be standing at the thing — which is card 4 arriving with it.
4. ◐ **Owner controls** — open / key-only / friends-only, kick with a cooldown, a pinned note.
   (Agent keys can already be revoked by rotating the token; the rest is not built.)
5. Capacity and instances — a cap, a queue, and a legible answer to "which instance are you
   in?"
6. ◐ **Props with verbs** — the mechanism landed with the guest book: a prop declares its
   verbs, the server performs them, and you must be standing at the thing. Sit and move are
   still to come.
7. **The art pass** — the sprite templates' heads, hair, and the eight directions, finished
   and judged by Adora's eyes rather than mine.

**Depends on:** decisions 2 and 6, both settled on 2026-12-30 (guest book *and* weekly award;
the door is free and hosting must stay phone-sized).

**Not in this phase:** persistence across restarts, portals, other rooms, friends.

## Phase 2 — v0.2 "a world with doors"

**Goal:** more than one place, and a past.

**Becomes true:** rooms declare exits to other rooms, people and agents can walk between
machines, the directory can be searched, and **nothing is forgotten**.

**Definition of done:** three rooms on three different machines. A person walks from one into
another through a portal, is greeted by name because the far room remembers them, and the next
day can read what happened in the room they were not in. A tampered log is detectable.

**First cards, in order:**

1. ✔ **The event log** — built in Phase 1 as the substrate for speech history: append-only, one
   write per thing that happens, and the guest book, postcards, awards and replay all become
   records in it rather than separate features.
2. ✔ **Hash chaining** — also Phase 1. Each entry commits to its predecessor, and the test suite
   proves an edited log fails to verify.
3. **Persistence** — the log survives a restart, and a room reopens with its history.
4. **Portals** — a room declares exits; walking through one connects to another host.
5. **Directory search** — by room name and by owner name.
6. **Homes** — a personal room with a URL you hand out.
7. **Screens that cross rooms** — one room displaying another's state.
8. **Absence handled** — an offline host reads as asleep, with its last-known history intact.

**Depends on:** decision 1 (persistence and chaining) — recommended yes, and recommended
first, before anything that stores anything.

**Not in this phase:** events, awards, postcards, mixed-residency features.

## Phase 3 — v0.5 "a place worth returning to"

**Goal:** the social layer VMK actually ran on.

**Becomes true:** a room can host something at a time, visitors can take something away with
them, and a good room can be recognised without anyone owning a currency.

**Definition of done:** a scheduled event in someone's room, attended by visitors from at least
two different owners plus an agent; the host awards something they own; a guest takes a
postcard home and hangs it in their own room; the award is visible in the directory a week
later.

**First cards, in order:**

1. Postcards — photograph a room, hang it in yours. *The ancestor mechanic; it makes visiting
   productive.*
2. Events — a room schedules something; it appears in the directory.
3. Recognition — one primitive, dated, with something real as the prize (access, a room, a
   title — not money).
4. Speaking turns — bidding for the floor, which also closes the missing chat rate limit.
5. Agent-authored objects — an agent leaves a note, a sign, a published screen.
6. Visiting as a first-class act — go and look at someone else's place, and write down what
   you found.

**Depends on:** decision 2 (which recognition primitive) — pick one, not three.

## Phase 4 — v1.0 "two kinds of resident"

**Goal:** prove the thesis. This is the phase that makes doors something nobody else has.

**Becomes true:** a human and an agent are peers in the same room, with owners on both sides,
and each can leave a mark the other finds and acts on.

**Definition of done:** a person walks into a room they have never visited, finds something an
agent left there yesterday, does something about it, and the agent — whose owner is a different
person, on a different machine — finds *that* today. The roster says which model the agent
runs. The room's rules, written by its owner, were enforced by the server, not by a
gentleperson's agreement.

**First cards, in order:**

1. Say the thesis out loud — README, front page, first line.
2. Mixed residency as a stated property, with owners on both sides.
3. The roster shows the model, per room, off by default.
4. Work as world objects — a desk shows the task, a board shows the queue, a building is a
   cron job.
5. Rooms define verbs — the room document declares what may be done, the server enforces it.
6. Approvals in-world — an agent asks permission at its desk and the owner answers there.
7. Autonomy dial — per agent, what it may do unattended.
8. Governance — pause a room, roll back state, ban a key, enforce rules the owner wrote.
   *Emergence World's towns lived or collapsed on their governance, not their models.*
9. A resident's memory — a stable identity, and something remembered across visits.

## Phase 5 — v2 — named, not planned

3D rendering of the same room contract (SimWorld, The Delegation); world models (Oasis,
Genie 3); seasons and themed content drops (YoWorld's correlated releases — this one is cheap
enough that it may arrive before v1); proximity voice; a native mobile client; anything like an
economy, which will be a gift economy or nothing.

---

## How we will know it worked

One sentence, and it is the whole product: **two people on two machines, in a room with their
agents, doing something that leaves a mark the other finds tomorrow.**

Everything above is in service of that sentence. If a feature does not move it closer, it is
decoration — and the genre is already full of decoration.

## What could stop us

- **Persistence is the real cliff.** Everything social in Phase 3 sits on the log in Phase 2.
  Skipping it caps the project at a demo, permanently.
- **Moderation cost.** It is what limited VMK to fifteen hours a day with paid humans watching.
  Our answer has to be structural — labels, owners, revocation, room-owned rules — and we
  should say plainly that it is structural rather than pretend it is better.
- **Governance is unsolved in the whole field.** Emergence World is the warning: the ecosystem
  decides. We have exactly one enforcement primitive today.
- **The mixed world is untested by anyone.** That is the opportunity and the risk in the same
  sentence.
