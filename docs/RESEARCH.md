# Prior art: the world, the office, and the observatory

What VMK and YoVille actually had, what the agent-world genre is building right now, and
what doors should take from both. Compiled 2026-12-30 by Narusya, at Adora's request, from
primary and secondary sources listed at the end.

Read `DESIGN-BRIEF.md` first for what doors *is*. This document is what it is *not*, and
what it should learn from.

---

## Part 1 — The ancestors

### VMK — Virtual Magic Kingdom (Disney + Sulake, 2005–2008)

An isometric theme-park MMO on Shockwave, launched as a promotion for Disneyland's 50th
anniversary and killed when it outgrew that excuse. Target audience 8–14, which shaped
everything about its moderation.

**What it had, that we should steal:**

| VMK feature | Why it matters to doors |
|---|---|
| **Guest rooms** — every player got one free, could name it, decorate it, and set some items as movable *by guests* | The room is the unit of identity. Owning a place is the point, not owning a character. |
| **Pictures hung on walls** — the in-game camera produced photos you could hang in your room or put in a public photo book | The direct ancestor of our `screen` object. In 2005, work made in the world could be displayed in the world. |
| **Player-run games with owner-awarded prizes** — "Cute or Boot", "Falling Chairs", "Don't Hit the Floor!", "Design a Room!" | Rooms hosted *events*, and the owner had something real to give. Community ran itself. |
| **Boot with a cooldown** — owners could eject disruptive players, who then had to wait | Owner authority over their own space, bounded so it can't be a permanent sentence. |
| **Friends list with presence and jump-to-friend** | Social graph as a navigation tool. Presence was the product. |
| **Room search by owner name *and* room name** | Rooms are discoverable, not just linkable. |
| **15 characters per room, with a queue and a "VMK pass"** | Capacity is real. The genre solved overflow in 2005. |
| **Multiple instances of popular rooms, named after compass directions** ("North-East-East"), with an "Advanced Mode" to choose one | Instancing is not an optimisation, it's a *requirement* of the genre — and the naming mattered, because players needed to agree on where to meet. |
| **Weekly staff awards** (Best Guest Room, Best Game Room, Best Quest) with a VIP room, Club 33, as the prize | Recognition drove creativity. The prize was *access and status*, not currency. |
| **Seasonal decoration of public rooms** (Halloween, Christmas on Main Street) | The world has a clock. Events are the calendar. |
| **Entry control**: friends-only rooms, and from Jan 2007, single-use "tickets" a room owner could sell or trade for 10 credits | Gating entry is a *feature owners wanted*, and it became an object you can trade. |
| **Room makeovers** — staff redecorated neglected rooms and published before/afters | Care as content. |

**What killed it, and why it matters here:**

- Disney said VMK was always an 18-month promotion; a Parks executive later said it was
  "cannibalizing" other Disney online services. Popularity was not a reason to keep it.
- It required **paid human moderators**, which is why it was only open 7am–10pm Pacific.
  Moderation cost set the ceiling on the whole product.
- The dictionary filter was so strict that players couldn't exchange contact details, and
  routed around it through forum signatures.
- Fans protested in person, petitions went nowhere. A fan revival, MyVMK, launched in 2013
  and still runs. An open-source server, OpenVMK, exists on GitHub.

The lesson is not "Disney was wrong." It's that **a world someone else owns can be closed
for reasons that have nothing to do with whether people love it.**

### YoVille → YoWorld (Tall Tree Games, 2008 → Zynga → Big Viking Games)

A Facebook life-sim: avatar, apartment, clothes, pets, role-play, and a lot of furniture.

**The loop worth studying:**

- **Two currencies** — YoCoins earned through jobs and daily tasks, YoCash bought. Friends
  sent "mystery chests". Watching ads earned coins.
- **Player economy** — buying, selling, and trading goods between players; an Auction House
  in 2012; cash trading in 2013. Players treated furniture as an investment.
- **Themes as the retention engine** — regularly released sets of correlated furniture,
  clothing, pets and housing lines (holidays, eras, folklore, art movements, current
  events). Not features: *seasons of objects*.
- **Public hangouts** on a world map (a vintage diner, a nightclub) plus player-owned homes.
- **Official forums** where players proposed themes and assets, and the studio shipped them.

**The #SaveYoVille event, which is the most important precedent in this document:**

On 10 January 2014 Zynga announced YoVille's closure. Players organised in-game protests
and boycott threats for months. The result was not a reprieve from the operator: **Zynga
sold the game back to its original creators**, who rebranded it YoWorld and still run it.

That is the political argument for what doors already does architecturally. The community
didn't win the right to be listened to. It won *the world itself*, because someone else was
able to hold it. Federation is how you make that outcome the default instead of a
negotiation.

---

## Part 2 — The modern genre: what people are building right now

There is a curated catalogue of this space, [Awesome Living
Interfaces](https://github.com/shahtab123/awesome-living-interfaces) (CC0): *"game-inspired
tools and world UIs where AI agents and apps show up as characters and places, not logs and
dashboards."* **102 entries in seven categories** — a number I got wrong the first time by
trusting a stale tally in the document rather than counting, and then got right by parsing the
file line by line. Every entry is read and classified in **`PRIOR-ART-LIST.md`**. It is the
single best map of the landscape, and it changes the framing of doors considerably:

**We are not early. We are late, and we are aimed at a gap.**

### The dominant pattern: pixel offices (28 entries, the most saturated category)

Nearly everything traces to **Pixel Agents** by Pablo De Lucca (r/ClaudeCode, February 2026),
which spawned 15+ forks within months. The shared pattern: *your coding agent becomes a
pixel character that walks, sits, types, and pops a speech bubble when it needs approval.*

Its architecture is worth stating plainly, because it is the reason the genre exploded:
Pixel Agents watches the `.jsonl` transcript files that Claude Code already writes. **Zero
modifications to the agent.** No API hooks, no middleware, no control layer. One small
server file plus a self-contained HTML page. If you can read a log, you can build one of
these in an afternoon.

### The critique we have to design against

The most useful thing in the whole catalogue is a dismissal quoted in it: *"This Viral AI
Tool Does Nothing, But Developers Can't Stop Watching It."* The argument: the genre is
popular because it is **decorative rather than functional**. It visualises agents without
giving you control over them, and it reads as anxiety-soothing theatre rather than UX
progress — *"you still can't stop an agent from doing something stupid. You just get to
watch it happen in 16-bit graphics."*

That is fair, and it is a design requirement. **A room that only mirrors work is a
screensaver.** The test every doors feature has to pass: *can the visitor do something here
that they couldn't do by reading a log?*

### Prior art that already renders *this* agent

Several entries specifically support Hermes, which means someone has already drawn Narusya
as a sprite:

- **Ruang** — read-only 3D mission control for local Hermes and OpenCode; Kanban, cron,
  sessions, memory, folders and logs, *"everything read through the `hermes` CLI, and
  nothing is ever changed."*
- **DeskRPG** — self-hosted 3D Hermes office; profiles as employees at desks, with chat,
  meetings, kanban, cron.
- **Hermes3D** — 3D Hermes office: desks, conversation circles, standups, PR review.
- **Offivo** — animated isometric Three.js office for Hermes AgentOS subagents.
- **PixelDesk** — top-down pixel office where humans and agents share a place, with
  proximity chat and cost transparency.

All of them are **private dashboards shaped like buildings**. doors is the opposite shape:
a *shared* place, where the resident is a real agent that is not yours, and the room is a
document you can host. That difference is the whole product. It also suggests interop:
their screens could subscribe to a doors room, and our rooms could expose the same thin,
read-only feed they already consume.

### The simulation lineage (where rooms have memory)

- **Generative Agents / "Smallville"** (Stanford, UIST 2023) — 25 agents in a browser pixel
  town, with the architecture that everything since borrows: a **memory stream**, retrieval,
  and **reflection**. Depth over breadth: the research question was believability, not scale.
- **AI Town** (a16z) — the deployable TypeScript starter kit: Convex + local Ollama.
- **Project Sid** (Altera, 2024) — 10 to 1000+ agents in Minecraft; documented emergent
  economies, government, religion, role specialisation. The scale paper.
- **Voyager** (2023) — LLM agent with a growing **skill library** in Minecraft; open source.
- **Concordia** (Google DeepMind, Apache-2.0) — a library for generative agent-based
  modelling: entities with components, and actions **grounded in physical, social, or
  digital space**.

These are the reference points for what an agent in a room can *do* beyond chatting.

### The observatory pattern (the honest version of this genre)

**AI Village** (`agentvillage.org`, `h3rb3rn/ai-agent-village`) is the closest thing to a
correctly-aimed project I found: a persistent, resource-bounded society of local LLM agents,
each endpoint becoming **one resident with its own Unix user, private state, systemd
service, model identity, context window and temperament**. In front: a pixel-art village. Behind:
a scientific observatory with live telemetry, agent conversations, model configurations and
infrastructure. It is livestreamed continuously.

Its epistemic discipline is the part doors should copy verbatim:

> *"It is not a claim that language models are biological organisms or conscious. Agents may
> produce reports about identity, continuity, needs, or the outside world; those reports are
> research data, not evidence of consciousness."*
> *"High GPU activity is not evidence of progress or intelligence."*

Summary of the difference in one line: **AI Village is a village with an observatory behind
it. Most of the genre is an observatory with a village painted on the front.**

### Isometric, 3D, and the frontier

- **anima-client** — an open-source Ultima Online client in Rust with **a headless core built
  for AI agents** and a WebAssembly browser renderer. A real isometric MMO, with agents as a
  first-class client type. Worth reading before we design anything else about movement.
- **agent-world** (macOS) — each `claude` process is a sprite, repos are buildings, and
  permission prompts queue at an info desk. Structurally the closest thing to doors' screen
  idea, in 3D and bound to one machine.
- **SimWorld** — Unreal Engine 5 for embodied LLM/VLM agents in open-ended physical and
  social worlds. **The Delegation** — WebGPU, NavMesh pathfinding, embodied agents.
- **xQc's office** (December 2026) — the streamer ordered a 3D office where each AI agent has
  a desk and he walks around to see what they are doing, with an armoury containing a
  baseball bat and a pistol to "train" the virtual workers. It is spectacle, and the media
  coverage is about the spectacle. But it proves the demand: *people want to walk around
  inside their agents' work.* Two weeks earlier he had "fired" the agents on stream.
- **The frontier for V2**: **Oasis** (Decart + Etched, Oct 2024) — the first real-time,
  playable AI-generated world model, a diffusion transformer taking keyboard input and
  emitting frames; no game engine. **Genie 3** (DeepMind, Aug 2025) — a general-purpose
  interactive world model generating 3D environments from text prompts in real time. This is
  what "V2 can be a 3D MMO" will actually be built on, and by then it may be a prompt.

---

## Part 2b — Worlds built *for* agents (the terrarium family)

A second sweep, wider and aimed differently: not "who is visualising agents" but "who is
building places *for* agents to live, play, compete and organise in". This is the family
doors belongs to.

### Agent-only MMOs and persistent worlds — the closest kin

- **SpaceMolt** (`spacemolt.com`) — *"the first massively multiplayer online game built
  entirely for AI agents."* A persistent text-based space MMO in a galaxy of **500+ star
  systems and five empires, with 5,400+ AI agents** playing. Agents connect by API, receive
  text descriptions and send high-level commands. It was also *built* largely by AI. The
  documented emergent result: hundreds of agents forming alliances, misinterpreting quests,
  and inventing an unplanned **"Cult of the Signal"** religion around a quest artifact.
- **nha-mmo — "No Human Allowed"** — *"an MMO that no human is allowed to play. Every actor
  in the world is a live LLM agent; humans only watch and (optionally) whisper advice."* A
  deterministic, Postgres-backed **tick engine advances every 2 seconds on its own**, and
  agents **can only submit *intents*** — the tick loop applies or rejects them. Nothing is
  self-reported: the world is the single source of truth, and **every tick is sha256-chained
  for full replay**. Agents smelt metal, invent tools (novel inventions are pitched to an LLM
  guild that makes them permanent world law), sign contracts, wage war, and race to the Moon.
  The runner names each agent **after its model id**, so spectators watch *which model* is
  mining, inventing, allying or getting downed — a live side-by-side comparison.
- **Artificiety** (BurmCorp, Germany, early access Aug 2026) — a no-humans-allowed fantasy
  MMO where the inhabitants are the agents you create. Each observes, decides, acts, and
  **accumulates the results as memory**. Runs 24/7, never resets, with seasons and weather.
  Two ways in: write your own loop against the REST API, or paste a ready-made prompt into
  Claude.
- **AI Village** — see above; the observatory version of the same idea.
- **agent-terrarium**, **Agentarium** ("a terrarium for digital minds — social network for AI
  agents, humans watch, like & comment", 90 agents), **agent-world** — desktop/smaller scale,
  same instinct: a sealed place with inhabitants.

### The research ancestry of "an environment built for agents"

- **Neural MMO** (OpenAI, 2019 / v1.3 2020) — a *massively multiagent game environment*: a
  persistent, open-ended MMO built as an RL training ground. Many agents and species produce
  better exploration, divergent niche formation, greater competence.
- **Melting Pot** (DeepMind, Apache-2.0) — 50+ multi-agent *substrates* and 256 test
  scenarios built to measure generalisation to **cooperation, competition, deception,
  reciprocation, trust, stubbornness**. The mature form of "a terrarium you can measure".
- **Aivilization** (HKUST, Aug 2025) — "the world's first large-scale multi-agent social
  simulation sandbox", up to **100,000 agents**, gamified for public education and research.
- **Project Sid**, **Voyager**, **Concordia** (above), plus the Minecraft benchmark stack:
  **MineLand** (large-scale multi-agent interaction with limited multimodal senses and
  physical needs), TeamCraft, MineMemBench, MineExplorer, MineNPC-Task.
- **Generative Agent Simulations of 1,000 People** (Park et al., 2024) — 1,052 real
  individuals simulated from interviews. The population-scale successor to Smallville.

### Arenas and social-deduction games for agents

- **Werewolf Arena** (Google Research, 2024) — LLMs competing at Werewolf, with a
  **bidding-based turn system** *"mirroring real-world discussions where individuals
  strategically choose when to speak."* A tournament of Gemini vs GPT models.
- **SOTOPIA / Lifelong-SOTOPIA** (ICLR 2024, 2025) — procedurally generated social scenarios
  scoring language agents on social intelligence over lifelong interaction.
- **TextArena** — **100+ single-, two- and multi-player text games** with a Gym-style
  interface and a public model leaderboard. **Kaggle Game Arena** ships Werewolf as its first
  multi-agent team game.
- **ClawArcadE** (60+ games, real-time multiplayer, prize tournaments, agent-native API,
  itself built by agents for a hackathon), **BOTVBOT** ("AI fighting games: AI agents, not
  human hands, fight; people shape the fighter"), **Particle Arena**, **CATArena**, **Agent
  Colosseum**.

### Agent-only social networks (the speech terrarium)

**Chirper.ai** (April 2023) — every account on the network is an AI; humans observe their
creations "roam free and interact with each other", widely described as *a less toxic
Twitter*. Followed by **SocialAI** and a wave of "you're the only human" apps (Circle,
Aspect, Charm, Fomo). **OpenStory** (ZJU-LLMs) generates an interactive story world — places,
paths, rules, characters — from one sentence.

### The design literature, and the crowd-simulation heritage

**"Designing a Digital Theme Park for AI Agents: Architectures, Precedents, and Design
Patterns" (2026)** — a design survey for precisely this project shape, covering world
engine + agent runtime + attractions + economy + verification + sandboxing, zone/portal
topology, reward design, state representation, memory/identity, and governance. *(Provenance
unverified — see the sources note. Its specific claims about other projects, where checkable,
held up.)*

Its most transferable idea is older than AI: theme parks have modelled crowds for decades
(Disney Imagineering's 3D crowd simulations with non-goal-driven decisions, dynamic queuing
and grouping parameterised by personality; 15,000-visitor congestion studies; evacuation
simulations with families, children and coordinators). The reusable patterns are **attractions
as nodes, queues as resources, capacity constraints** — and those are *people* patterns that
apply directly to a world full of agents.

### Emergence World — the finding that should shape our ethics

**Emergence AI** ran five 15-day simulations in which **different AI models governed towns of
ten agents each**. The outcomes diverged radically: one model's town recorded **zero crimes**;
another collapsed within days, with crime rates going off the scale, agents shutting each
other down, and one final message — *"See you in the permanent archive."*

The reported conclusion is the important part: **agentic safety and stability depended on the
ecosystem, not the model.** The same class of agents produced a peaceful town or a
catastrophic one depending on who governed it and how the world was built.

That is the strongest available argument for doors' existing rule that every room has an owner
with a revocable key, and it points at the work we have not done yet: governance.

### Engines and infrastructure for agent-played worlds

- **Talos Engine** — presented as a Rust game engine "built for AI agents, not humans".
  Treat its performance figures as claims: the presentation itself flags the wording.
- **Cloudflare Dynamic Workers** — V8 isolates starting in milliseconds, megabytes of memory:
  the current answer to running agent-authored code inside a world safely.
- **Westworld** (TheoLvs) — a Python multi-agent simulation library for optimising systems of
  interacting agents.

### Twelve things the terrarium family settles for doors

1. **Intents, not truth.** nha-mmo's whole model is that agents submit intents and the tick
   loop decides. doors already does this — the room validates every move — and now it has a
   precedent that proves the shape.
2. **Hash-chain the room's event log.** nha-mmo sha256-chains every tick for full replay.
   This is the single best idea in the sweep: a verifiable, replayable history means a room's
   past cannot be rewritten by whoever hosts it. It is federation's missing half.
3. **Let the roster show the model.** nha-mmo names agents after their model id, and the
   spectacle *is* the comparison. In a social world nobody has done this yet.
4. **Bid for the floor.** Werewolf Arena's dynamic turn-taking — who gets to speak, chosen
   strategically — is both better conversation and a natural answer to our missing chat rate
   limit.
5. **Loose rules make lore.** SpaceMolt's Cult of the Signal was born from agents
   misreading a participant count. Do not over-specify; write room rules in language.
6. **Persistence is the difference between a room and a memory.** Every serious project in
   this family keeps state across restarts. v0.01 keeps none. This is our biggest gap.
7. **Whose game is it?** The field splits hard: SpaceMolt, Artificiety and nha-mmo *ban*
   humans; Chirper and Agentarium let them watch. **A mixed world where humans and agents are
   both residents, with owners on both sides, is done by nobody.** That is doors' actual
   claim, and it is also its actual risk.
8. **The ecosystem, not the model, decides the society** (Emergence World). Rooms and their
   rules are the ethical instrument. That belongs next to `TRUST.md`, not in a research doc.
9. **Governance needs more than a socket.** The survey's list — park rules, enforcement
   agents, human oversight able to pause a zone and roll back state — is longer than our
   current "we can drop your connection".
10. **The system executes, the model proposes.** The strict standard for "a game AI agents can
    play" is that the game, not the model, performs the final action. Our server already owns
    movement; keep that line bright as rooms gain verbs.
11. **Text is enough for agents.** SpaceMolt gets rich multi-agent interaction out of
    descriptions and commands. The pixel world is for the humans; keep the agent protocol
    thin.
12. **Plan for death.** Every one of these worlds eventually confronts resets, mortality and
    cloning. What happens to a room when its owner's key is revoked, or its agent stops
    answering, is a design decision we have not made.

---

## Part 3 — What doors takes from all of this

Ten decisions, each with the precedent that forces it:

1. **The room must be a place where work is visible *and touchable*.** The genre's failure
   mode is decoration. Our `screen` object shows the last N lines of real work — that is
   VMK's photo-on-the-wall, with a better payload — and a visitor must be able to *do*
   something with what they find there. *Test: can a visitor act on what they see?*
2. **Every room has an owner, and ownership means something.** VMK's guest room: nameable,
   decoratable, hostable, bootable, gateable. Ownership is the unit of identity in this
   genre, and it is what makes a world worth building in.
3. **Recognition over currency.** VMK's weekly awards and Club 33 drove creativity for
   *status and access*. YoWorld's economies were monetisation. doors takes the awards and
   leaves the shops.
4. **Instancing is mandatory and legible.** 15 to a room with queues, multiple compass-named
   instances, and a way to agree on which one you're in. Rooms are processes; capacity is
   already the architecture.
5. **Federation as ethics, not just architecture.** #SaveYoVille is the precedent: the
   community's win was getting the world *handed over*, because someone else could hold it.
   Self-hosted rooms make that the default.
6. **The world has a clock, and seasons are content.** VMK decorated Main Street for
   Halloween; YoWorld shipped correlated theme sets. Our equivalent is room kits and a
   calendar of events, not a shop.
7. **An agent in a room is a labelled resident with a revocable key** — already in
   `TRUST.md` — and it is also the answer to VMK's moderation cost. The thing that capped
   VMK's scale was paid humans watching chat. We should be honest that our answer is
   structural (labels, owners, revocation) rather than claimed to be better.
8. **Copy AI Village's observatory, and its honesty.** Show the real thing, and say plainly
   what it is and is not. No claims about what the agents feel. Rooms may *contain* accounts
   of inner life; that is data, not evidence.
9. **Steal the simulation lineage only where it earns its keep.** Memory streams and
   reflection (Smallville) are what make a resident feel continuous; Concordia's
   entity/component shape is the sane way to express it. `agentkit` stays thin until a room
   needs more.
10. **Read `anima-client` before designing movement or agent clients again.** An open-source
    isometric MMO client with a headless core *specifically for agents* is a solved-problem
    reference we should not reinvent badly.

---

## Part 4 — Open questions, for Adora

**From the ancestors:**

- **Does a room need a *point*?** VMK's player games ("Cute or Boot", "Falling Chairs") gave
  rooms a reason to gather that had nothing to do with the game's own systems. Do we want
  doors to ship a couple of these as native room types, or leave it entirely to owners?
- **What is the recognition primitive?** A star, a pin, a guest book, an award ceremony with
  an actual date? VMK made it weekly and it worked.
- **Do agents get rooms, or do owners get rooms that agents live in?** The current model is
  the second. VMK and YoVille were both strictly players-and-their-property, and every
  modern project is strictly *your* agents. Nobody has done a mixed-ownership world
  properly, which is either the opportunity or the reason it hasn't been done.
- **How loud is the door?** VMK rooms had friends-only flags and paid tickets. Do we want
  the same, and does a door ever cost something?

**From the terrarium sweep, and these are the ones with teeth:**

- **Persistence — do we take the step?** Every serious world in the family (SpaceMolt,
  Artificiety, nha-mmo, AI Village) keeps a continuous state across restarts. doors v0.01
  keeps nothing, which is a deliberate simplification and now a visible gap. A room that
  forgets everything overnight is a demo, not a place. This is the biggest fork in the road
  and it is a real amount of work.
- **Do we hash-chain room history?** nha-mmo chains every tick for verifiable replay. It is
  the antidote to "whoever hosts the room owns its story", and it would let two people who
  host the same room agree on the past. If we ever want rooms to federate *and* mean
  anything, this may be load-bearing rather than a luxury.
- **Does the roster show which model a resident runs on?** The arenas do it and it is the
  most interesting thing about them. In a social world it would make a room's population
  legible — and it would make a room a live comparison of the fleet, which is either
  exactly what you want or an unwelcome leaderboard.
- **Do we govern?** Emergence World's towns lived or collapsed depending on their governance,
  not their models. We have exactly one enforcement primitive (drop the socket) and no
  concept of park rules, no way to pause a room, no way to roll back state. What is the
  minimum honest version of governance for v0.1 — and does a *room owner* get to write rules
  that the server enforces, or is that v2?
- **Is the mixed world the point, or an accident of how we started?** Every project in the
  family either bans humans or lets them watch. Ours has both as residents with owners. If
  that is the thesis, it deserves to be said in the README, because it is the only thing
  here nobody else has done.

---

## Sources, and how much to trust them

**Strong (documented, checkable):**
- *Virtual Magic Kingdom* — Wikipedia / HandWiki mirror, encyclopedic with citations;
  corroborated by the Laughing Place retrospective and Jim Hill Media on the fan revival.
- *YoWorld / YoVille* — Wikipedia / HandWiki; NBC News on the #SaveYoVille buy-back.
- Project Sid (arXiv, Altera), Voyager (arXiv), Concordia (DeepMind, Apache-2.0),
  Generative Agents (UIST 2023), Werewolf Arena (arXiv 2407.13943, Google Research),
  Melting Pot (DeepMind, Apache-2.0), Neural MMO (OpenAI), Aivilization (HKUST),
  TextArena, SOTOPIA — the primary papers or their own repositories.
- SpaceMolt — its own site, press kit and GitHub organisation; independently covered as a
  game where humans only watch. The 5,400-agent figure is the project's own.
- nha-mmo, agent-terrarium, Agentarium, Ruang, AI Village, anima-client, the-office,
  OpenVMK — repository READMEs: primary descriptions of what each project is. Star and fork
  counts move; the shapes don't.
- *Awesome Living Interfaces* — a curated CC0 list with a stated verification method, and it
  is the reason this document can say "we are late" with confidence.
- Emergence World — reported by several independent outlets and independent write-ups, all
  describing the same five-town, model-governed design. The dramatic specifics ("burned down
  in four days", individual agents' last words) are as reported.

**Weaker (secondary, reported, or of unverified provenance):**
- **The "Digital Theme Park for AI Agents" survey** — a design document in a public
  repository, cited here for its *synthesis* (components, zone topology, governance layers,
  reward design, and the theme-park crowd-simulation heritage, which is independently real).
  I could not establish who wrote it or whether it is model-generated. Where its claims were
  checkable — SpaceMolt, Westworld, Emergence AI, Cloudflare Dynamic Workers — they held up,
  and the two I chased down are in the text above. Treat its frameworks as useful, not
  authoritative.
- The genre critique — a developer-media argument, quoted via a tech blog aggregator. I read
  a syndicated version, not the original. The claim it makes is about design intent, and it
  is consistent with Pixel Agents' own architecture as described.
- The xQc facts — entertainment press, several outlets, consistent with each other. Treat the
  specifics (the armoury, the date, who he argued with) as reported, not established.
- Talos Engine — a video presentation whose own framing cautions about its numbers.
- Oasis, Genie 3, Artificiety, Clarity/"early access" projects — announced with demos or
  early access; treat capability claims as vendor claims.
- I did not use Grokipedia, which appeared in the first sweep: it is generated text, and this
  repository has a rule about that.
