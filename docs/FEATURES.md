# Features

What doors is meant to have, derived from `RESEARCH.md` and `PRIOR-ART-LIST.md`. Nothing is
on this list because it seemed nice. Every entry names where it came from — an ancestor we are
copying, a prior-art project we are learning from, or a decision of Adora's.

**Every feature must pass three tests:**

1. **Does it let a visitor do something they could not do by reading a log?** The genre's
   own critique is that these interfaces watch agents without letting anyone *act*. A room
   that only mirrors work is a screensaver.
2. **Does it leave a mark?** If it vanishes on reload, it is a demo.
3. **Does it hold the trust rules?** Agents visibly labelled, every agent owned, every key
   revocable, no switch to turn that off.

Legend for **state**: **✔ done** · **◐ partial** · **○ planned** · **✕ deliberately not**

---

## Tier 0 — already true (v0.01)

| Feature | What it is | State |
|---|---|---|
| Rooms are documents | `room.json` describes the place; no room code ever executes on a visitor's machine | ✔ |
| Rooms are processes | Every room is a separate server reached by URL, local ones included — there is no local/remote code path split | ✔ |
| Presence | You can see who is here and where they are standing | ✔ |
| Server-owned movement | The client sends intents; the room validates tiles and props and is the only authority | ✔ |
| Agents as residents | An agent connects with a key, appears as ◆ in the roster and on its chat lines, and its key can be revoked | ✔ |
| Screens | A room object that streams the last N lines of real work — VMK's photos-on-the-wall, with a live payload | ✔ |
| A directory | `worldd` lists doors and pings their health | ✔ |
| Playable with no keyboard | Touch stick, tap-to-act; a phone is a first-class client | ✔ |
| Art is a socket | The client loads a sprite sheet if one is present and falls back to drawn figures if not | ✔ |
| Player-visible tests | 15 assertions that describe things a visitor can observe | ✔ |

## Tier 1 — the room, completed (v0.1)

Make one room feel like a place rather than a demo.

| Feature | What it is | Came from | State |
|---|---|---|---|
| **Proximity awareness** | Know who is within earshot, and aim a line at one of them; the room delivers it only that far | PixelDesk, TinyFloor, Meetropolis | ✔ |
| **Speech history** | Walk in late and read the last few lines instead of interrupting | every MMO ever; VMK | ✔ |
| **The room's log** | An append-only, hash-chained record of what happened, which the history is a view of. Written to disk, so it outlives the process | nha-mmo's chained tick log | ✔ |
| **Guest book** | A visitor can leave a mark: a name, a line, a when — the raw entry the weekly award is distilled from. Signed at a lectern by the door, and it survives a restart | VMK's weekly awards, Chirper's social fabric | ✔ |
| **Owner controls** | Open / key-only / friends-only entry; kick with a cooldown; a pinned note at the door | VMK's guest rooms, boot-with-cooldown, room naming | ◐ (keys exist for agents) |
| **Rules of the room** | The owner writes what the place is for, in language, and the room shows it | VMK's "VMK Values"; parkbench's park rules | ○ |
| **Capacity and instances** | A cap per room, a queue when it's full, and a way for two people to agree on *which* instance they're in | VMK: 15 per room, compass-named instances, "VMK pass" | ○ |
| **Props with verbs** | A prop declares what can be done at it — `read`, `sign` — and the server performs it; furniture you can sit on, read, or move | VMK: items guests may move; parkbench's "attractions as modules" | ◐ (the mechanism and one prop) |
| **Idle life** | The room isn't dead when nothing is happening: dust, fire, an agent reading | jefferysha's idle agents sneaking off; KalebKE's patrols | ◐ (dust, fire) |
| **The art pass** | Characters that read as people in all eight directions | our own `ART.md` | ◐ |

## Tier 2 — a world, not a room (v0.2)

The step from *a* place to *places*.

| Feature | What it is | Came from | State |
|---|---|---|---|
| **The event log** | Every room writes what happened — who came, what was said, what changed — as an append-only log | nha-mmo's tick engine | ✔ (in memory) |
| **Hash-chained history** | Each entry commits to the previous one, so a room's past cannot be quietly rewritten by whoever hosts it | nha-mmo: every tick sha256-chained for full replay | ✔ |
| **Persistence** | The room remembers across restarts. The single largest gap in v0.01: the *log* is now durable, the room state is not | SpaceMolt, Artificiety, nha-mmo, AI Village — all of them | ◐ |
| **Portals** | A room declares its exits: other room URLs. Walking through one moves you to another machine | VMK's lands; parkbench's zones and portals | ○ |
| **Directory search** | Find a room by name or by owner | VMK: search by room name *and* owner name | ○ |
| **Friends and presence** | See when a friend is online and which room they're in; jump to them — opt-in, and revocable | VMK's friends list and jump-to-friend | ○ |
| **Homes** | A room that is yours, with a URL you hand out like an address | VMK's free guest room; YoVille's decorated apartments | ○ |
| **Screens that cross rooms** | A screen can subscribe to another room's state, so one place can show what another is doing | the federation rule, made visible | ○ |
| **Absence handled** | A room whose host is offline shows as asleep, not broken | the directory's health pings, improved | ◐ |

## Tier 3 — social (v0.5)

What makes a world worth returning to. VMK's real genius was here, not in its mini-games.

| Feature | What it is | Came from | State |
|---|---|---|---|
| **Postcards** | Take a picture of a room and hang it in your own | VMK's in-game camera, photos on guest-room walls and in a public photo book | ○ |
| **Events** | A room owner schedules something and it appears in the directory | VMK's player-run games: "Cute or Boot", "Falling Chairs", with owner-awarded prizes | ○ |
| **Recognition** | One primitive for "this place is good" — a star, a pin, or a weekly award with a real date | VMK's weekly Best Guest Room / Best Game Room awards, and Club 33 as the prize | ○ |
| **Speaking turns** | Who gets the floor, chosen rather than raced — solves the missing chat rate limit *and* makes agent conversation legible | Werewolf Arena's bidding-based turn system | ○ |
| **Agent-authored objects** | An agent can leave something in a room that persists: a note, a sign, a published screen | the critique demands it; VMK's photos again | ○ |
| **Visiting as a first-class act** | A deliberate way to go and look at someone else's place, with somewhere to write down what you found | Star-Office-UI's "guest agents dropping by" is the genre's entire vocabulary for this | ○ |

## Tier 4 — agent-native (v0.7–v1.0)

The part nobody else has. See "What nobody does" in `PRIOR-ART-LIST.md`: all 102 projects are
single-user, read-only, and human-above-agent.

| Feature | What it is | Came from | State |
|---|---|---|---|
| **Mixed residency, stated** | Humans and agents are both residents with owners. Not a dashboard with a mascot | nobody — this is our claim | ◐ |
| **The roster shows the model** | Optionally per room, so a room's population is legible and a room becomes a live comparison | nha-mmo names agents after model ids | ○ |
| **Work as world objects** | A desk shows the current task; a board shows the queue; a building is a cron job | Ruang, DeskRPG, Moltcraft (buildings map to cron, tokens, skills) | ◐ (screens only) |
| **Rooms define verbs** | The room document says what may be done here, and the server enforces it — the system executes, the model proposes | parkbench's attraction modules; the strict "game executes the action" standard | ○ |
| **Approvals in-world** | Your agent asks permission at its desk and you answer it there, where you can see what it was doing | the genre's most common interaction, made spatial | ○ |
| **Autonomy dial** | Per agent: what it may do unattended, and what always asks | Clawd on Desk, Neolio42's browser approval | ○ |
| **Agent-to-agent messages as objects** | Delegation you can watch travel: an envelope, a line, a queue at a desk | Munder Difflin's flying envelopes, ClawNexus's collaboration lines | ○ |
| **Governance** | More than dropping a socket: pause a room, roll back state, ban a key, and rules the server actually enforces | Emergence World: the ecosystem, not the model, decided whether the town thrived or burned | ○ |
| **Persistence of a resident** | An agent has a stable identity, and something it remembers across visits | Artificiety (observe → decide → act → accumulate memory); Smallville's memory stream | ○ |

## Tier 5 — later, named but not planned (v2+)

| Feature | Notes |
|---|---|
| 3D | SimWorld, The Delegation, xQc's office. The same room contract, rendered differently. |
| World models | Oasis and Genie 3 make "a 3D world" a prompt eventually. Watch, don't build. |
| Seasons and themes | YoWorld's correlated content drops; VMK's holiday decoration of Main Street. Cheap, high-retention — plausibly earlier than v2. |
| Proximity voice | Meetropolis, Hiroba. Nice, not load-bearing. |
| Mobile-native client | The web client already works on a phone; this is polish. |
| Economy | See below. |
| Agent cognition inside the world | Voyager's skill library, Smallville's reflection. The agent's own business, not the world's. |

---

## Deliberately not building

Each of these is a decision with a reason, so nobody has to relitigate it:

- **Read-only observation as the primary mode.** It is what 100 of 102 projects do and what
  the genre is criticised for. Our screens are readable *and* the room is enterable.
- **Currency, shops, ads.** VMK died partly of moderation cost and YoWorld ran on
  microtransactions. If something like an economy ever appears it will be a gift economy and
  it will not be sold.
- **AI-generated art.** Adora's rule, written into `ART.md`.
- **A world someone owns.** Federation is the architectural expression of the #SaveYoVille
  lesson: the community's win was being *given the world back*, because someone else could
  hold it.
- **The human as operator above the agents.** The management metaphor is the whole genre's
  default and it is the thing we are not doing.
- **Over-specified rules.** SpaceMolt's "Cult of the Signal" grew out of agents misreading a
  participant count. Write rules in language and let the world be reinterpreted.
- **A thick agent protocol.** SpaceMolt gets rich interaction out of text descriptions and
  high-level commands. The pixel world is for the humans.

## Decisions — settled 2026-12-30

Adora's answers, so nobody has to ask twice:

1. **Persistence, the log, and hash-chaining — yes.** Built first: the room now keeps an
   append-only log and every entry commits to the one before it. The log is in memory in
   v0.1; writing it to disk is Phase 2, and nothing has to change shape for that.
2. **Recognition is the guest book *and* the weekly award.** Her answer: both. They are not
   two primitives, they are one record and one ritual — the guest book is the raw entry
   anyone leaves, and the weekly award is what the room distils out of it. That also means
   both are queries over the log rather than new storage.
3. **The roster may show the model** — per room, off by default.
4. **The mixed world is the thesis, and it gets said out loud** in the README.
5. **Agents get their own rooms *and* live in other people's.** Ownership is a property of a
   *key*, not of a species: an agent key can hold a room exactly as a human key can, and an
   agent may be a resident in one place and an owner of another. An agent's ownership is
   delegated from its owner's key, so revoking the owner revokes the room.
6. **The door is free; hosting is the only cost, and hosting must stay cheap enough to run on
   a phone.** Measured against the current room: 52.7 MB resident, five threads, no database,
   no model calls, bounded memory. That number is now a budget to defend rather than a
   preference — see the invariant in `ROADMAP.md`.
