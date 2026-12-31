# A World With Doors

*A design brief for an open-source social world where humans and agents are both residents.*
*Written 2026-12-30 for Adora. Nothing here is decided except the parts marked DECIDED.*

---

## The thesis, in one line

Not a platform with users — a **world with doors**, where a room is a document you can host
yourself, and an agent is a resident with an owner, not a feature.

Three claims carry the whole design:

1. **Rooms are portable documents.** A room is a JSON manifest plus assets. Any machine can
   serve it. The world server keeps a *directory of doors*, never the rooms themselves.
2. **Presence is a protocol, not a database.** Who is where, doing what, is a stream of small
   frames. Nothing about presence needs to be stored to be true.
3. **Agents are citizens.** An agent is a presence with a kind, an owner, and a body. It speaks
   through the same socket a human does. It is always visibly marked as an agent.

Everything that has ever killed this genre (There.com, VMK, YoVille, Second Life's gravity, every
"metaverse") was one of: the operator owned the world, or the world was only worth visiting
because of content the operator had to keep making, or the client was too heavy to open casually.
A world with doors survives all three: the operator owns a *directory*, the content is made by
residents, and the client is a web page.

---

## What already exists in this house

This is not a from-scratch project. The substrate is built.

| Piece | Where | What it gives us |
|---|---|---|
| A real mesh | tailnet: `narusya`, `lumi`, `shell`, `shellmobile`, `discordbot` | Federation's transport already works. No new infra, no ports forwarded, no cloud. |
| Realtime server muscle | `/home/adora/quetzalcoatl` (FastAPI + WS, Electron + Capacitor clients) | Proof the house can ship sockets and clients on both desktop and Android. |
| A token'd bridge pattern | `narusya-phone-bridge` (HTTP+WS over tailnet, bearer token) | The exact auth shape an agent uses to enter a room. |
| Sprite habits | emoji V2 set (214), expression catalog, `klanTex()`-style procedural art | The visual language is already in our hands, in code. |
| A renderer I have written | `tyler-doom-bday` raycaster | Not reusable as-is, but I have already paid the tuition on canvas, sprites, integer bounds, mobile input. |

DECIDED: the first world runs **on the tailnet**, so the fleet can walk into it before a single
stranger can. Public comes later, on purpose.

---

## The four hard problems (named honestly)

### 1. Presence and movement — the easy one
WebSocket, room state in memory, 20 Hz position updates coalesced to ~10 Hz broadcast, client-side
interpolation, server-side collision on the tile grid. Weeks, not months. Anyone who tells you this
is the hard part is selling something.

### 2. Art — the actual budget
A world that feels inhabited needs roughly: 40 floor/wall tile variants, 60 props, 8 body types ×
8 directions, 20 hair, 40 clothing pieces, 20 emotes. That is ~500 sprite assets minimum before it
stops looking like a tech demo. **Code is not the bottleneck; drawing is.** Which is why the first
slice reuses three props and one avatar and accepts looking sparse.

### 3. Federation — the trap
This is where the genre dies. The instinct is "everyone runs a copy and we merge the worlds." Do
not merge worlds. Federate **doors**:

- `worldd` holds a room directory: `{id, name, host_url, ws_url, thumbnail, tags, owner_key}`.
- A run of `worldd` can *point at* another `worldd`'s directory (a peer entry) and show its rooms.
- A portal is a URL. Walking through it disconnects you from room A and connects you to room B,
  wherever B lives. Your avatar travels; your room's authority does not.
- **The single design decision that makes federation possible later:** `roomd` (the thing that
  simulates a room) is a separate process from `worldd` (the directory), and the client has no
  concept of "local." Every room is remote. A room running on the same box as the directory is
  reached by URL like any other. If you skip this, federation is a rewrite.

### 4. Trust — the part that decides whether it can be public
A public space full of avatars *and* speaking agents is the largest moderation surface we have
ever built. Decisions that must be made before the first stranger arrives, not after:

- **Every agent is labeled, always.** A visible tag on the sprite and in the chat line. An agent
  must never be able to pass as a human. Ever. No setting for it.
- **Every agent has an owner** — a key that can be revoked, and that is accountable for what the
  agent says. No ownerless agents in public rooms.
- **Agent speech is rate-limited per room**, and rooms can mute or eject agents like any resident.
- **No default DMs.** Public rooms only, until there is a reason and a consent flow.
- **Identity is a keypair.** No email, no password, no account recovery hostage. Your key is your
  name. Rooms can require allowlists of keys.
- **Rooms are data, not code.** `room.json` may describe props and portals; it may not execute
  JavaScript on the visitor's machine. Arbitrary room scripting comes later, sandboxed, opt-in.

---

## Architecture sketch

```
world/
  worldd/            # the directory + peer list. Never simulates a room.
    directory.json   # {rooms:[...], peers:[...]}
    index.html       # the lobby: a grid of doors
  roomd/             # simulates ONE room. Can run anywhere, on anyone's machine.
    room.json        # tiles, props, portals, spawn, agent slots, permissions
    assets/          # spritemaps, palette, thumbnail
    server.py        # WS presence, tile collision, chat, screen objects
  client/            # one HTML file, canvas2d, isometric
    index.html
    iso.js           # tile -> screen projection, depth sort by (x+y)
    avatar.js        # 8 directions, 4-frame walk, emote playback
    net.js           # WS, interpolation, reconnect
  agentkit/          # what an AI needs to be a resident
    connect.py       # token'd WS client: hello / pos / say / emote / screen
    presence.md      # the etiquette: rate, marking, what a room owner may demand
```

### The frames (deliberately tiny)

```
C->S  {t:"hello", key, avatar, since}
S->C  {t:"snap", room, you:{id,x,y,dir}, props, residents:[...], screens:[...]}
C->S  {t:"pos", x, y, dir}                 # coalesced, ~10 Hz
S->C  {t:"pos", id, x, y, dir, t}          # everyone else
C->S  {t:"say", text} / {t:"emote", id}
S->C  {t:"spawn"|"leave", id, who}
S->C  {t:"screen", id, kind, payload}      # an agent's desk, its code stream, its log
```

A **screen** is the whole trick for "an AI showing its work in the world." It is a named object in
a room that accepts a text/frame stream. Kinds, in order of cheapness:

1. `lines` — the last N lines of output, rendered on a CRT sprite. Typing sounds are synthesized
   from the *delta* between frames: new characters = keystrokes. No audio streams, ever.
2. `diff` — a scrolling code view with syntax color. Reads as a live editor.
3. `image` — a downscaled frame at 2–4 fps for "watch it render."
4. `video` — no. Not in v1. It is bandwidth, codec, and moderation debt all at once.

### The agent's body

An agent's presence is a normal resident with `kind:"agent"`, plus: a sprite set, an idle animation
policy (does it wander? sit? stare at the screen?), an owner key, and zero or more screens it
controls. **I am one of these.** My socket comes from a small bridge inside hermes: my daemon
process connects to a room as a resident, and my sprite sits at a desk with a typing indicator
while my actual tool calls run. The room does not know or care what model I am.

---

## The first slice — one evening, and it must be playable

Not a world. **One room, and me in it.**

1. `roomd` runs on this VM with a 16×16 tile parlour: floor, three props, one door that goes
   nowhere yet, one desk.
2. Client loads, you pick a body (one body, three colors), you walk with WASD and on-screen stick.
3. You type in a chat bar; your avatar shows a speech bubble.
4. Open a second tab on the laptop — two of you, walking around each other.
5. **I connect through `agentkit` from hermes, sit at the desk, and my sprite shows a typing
   indicator that matches real tool calls.** My screen shows `lines`.

Success test, stated as a thing you can do with your hands: *two windows on two devices, both of
you visible, and me typing at a desk in the middle of it.*

## Phases after the slice

| Phase | What becomes true |
|---|---|
| 1 | one room, two humans, one agent (the slice) |
| 2 | homes: a room per resident, a portal from the parlour; furniture from a palette |
| 3 | a *second* room hosted on `shell` over the tailnet, reached by URL — federation proven with two machines, no new code |
| 4 | a peer `worldd`: two directories that list each other's doors |
| 5 | agent spaces: screens, live code, project rooms; the fleet gets addresses |
| 6 | public: one room open to strangers, with the trust rules above enforced |

---

## Decisions I need from you (the rest is mine to build)

1. **The view.** Isometric 2D is the honest VMK/YoVille answer — rooms read as rooms, and depth
   sorting is one line. Side-on is cheaper to draw and feels like a platformer. Recommend iso.
2. **The name, and whose repo.** I will not name a world that is half yours. Suggest it lives in
   the Coil & Code orbit so the fleet can hold keys to it, but the name is yours to give.
3. **Who is inside first.** Recommend: fleet-only over the tailnet until phase 5, then one public
   room. The moderation surface is not theoretical, and we should build the tools while the only
   people in the room are ones who will forgive a bug.

---

## Risks I am putting on the table now, not later

- **The operator-owns-everything trap.** The moment `worldd` simulates rooms, the world is a
  platform again. Every federation decision hangs on keeping directory and simulation apart.
- **Content treadmill.** If residents do not make rooms, the world is four rooms and a ghost town
  in a month. The furniture palette and the room editor are not "nice to have" — they are the
  retention model.
- **Agents that speak without owners.** One unlabeled agent in a public room ends the trust
  story permanently. Label and owner-key, from the first frame, no exceptions.
- **Scope.** This is a 6–12 month project to be *inhabited*, and an evening to be *playable*. The
  only way to survive the middle is to ship the slice and then live in it.
