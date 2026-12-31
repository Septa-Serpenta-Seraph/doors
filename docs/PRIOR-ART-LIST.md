# Prior art, itemised

All 102 entries from the [Awesome Living Interfaces](https://github.com/shahtab123/awesome-living-interfaces)
catalogue (CC0), read and classified one by one, with what each is and what it is worth to us.
Compiled 2026-12-30. See `RESEARCH.md` for the synthesis and the ancestors (VMK, YoVille).

*I read the catalogue's own tally first and quoted it; it was stale. The real count is 102,
verified by parsing the file line by line.*

---

## What recurs, mechanically

Read across all 102 and the same parts keep showing up. These are the genre's solved
problems, and anything we build should assume they are table stakes rather than invent them:

| Mechanic | How it shows up | Examples |
|---|---|---|
| **Status → animation** | an agent's state drives what its sprite does: thinking, typing, blocked, celebrating, patrolling, resting | KalebKE's lifecycle hooks (think/whiteboard/code/celebrate); jefferysha's idle agents sneaking off to play Minecraft "no tokens"; Outworked's 8-bit soundtrack |
| **Speech bubble for approval** | the single most common interaction in the whole genre: the agent asks, in a bubble, and you answer | Pixel Agents (the original), Clawd on Desk, Neolio42's browser approval for risky bash commands |
| **Click the agent → its session** | the sprite is a handle for the real thing behind it | fakeou's click-to-terminal; Ruang's read-only drill-down; Extalia's reviewed hooks |
| **Rooms *as* the work** | the space is a semantic map of the system, not decoration | Codemap (folders become rooms, files become desks, ordered by git activity); PixelOps (code bench → terminal → research → test → deploy); AgentMove's 9 zones; PepeClaw's 8 task rooms |
| **Cost and tokens on screen** | spend made visible as a feeling | Ctrl, Outworked, pixel-agent-desk's heatmap, ClawNexus's token charts, PixelDesk's "cost transparency" |
| **Message passing drawn** | delegation as a physical object moving between characters | Munder Difflin's flying envelopes; ClawNexus's collaboration lines; wickedapp's animated delegation chains |
| **Meetings and standups** | agents gather at a place to talk | My Virtual Office, Hermes3D's conversation circles, Claw3D, DeskRPG |
| **Day/night and weather** | the world has a clock | My Virtual Office, Agentshire (day/night + weather + seasons), Garden Office |
| **Layout editors** | people want to build the place, not just watch it | Agentshire's map editor and citizen workshop, The Delegation's team editor, Claw3D's layout builder, piraminet's collision-map editor |
| **Themed worlds** | one engine, many skins | agent-town library (7 environments: office, space station, pirate ship, town…), openclaw-office desktop (medieval/metropolis/cyberpunk), Bit Office (12 themes) |
| **Proximity chat** | talk to whoever is near you | PixelDesk (proximity chat), TinyFloor (walk-to-talk), Meetropolis (proximity spatial audio/video), Hiroba (P2P voice) |
| **Mobile companion** | check in from a phone | opencode-pixel-office (QR pairing), RoadBitOffice (mobile pair-code), Clawd on Desk (PWA) |
| **Replay and inspection** | the past is reviewable | AgentViz (session replay), ALICE PROJECT (Phaser replay UI), openClawOffice (timeline debugger), Ctrl (session inspector) |
| **Pets and mascots** | the office has animals | pixtuoid (office cat/dog), Clawd on Desk, iRIXI (animal colleagues), KalebKE (per-project furniture *and pets*) |
| **Agent self-growth** | the population changes itself | harishkotra's office where agents hire interns; EverLoop (hire agents, give each team a floor); aphae (relationships, aging, death, a RimWorld-style Drama Director) |
| **Multi-model side by side** | different models in one view, compared | Ctrl (7+ agents across 4 IDEs), Agent Guild (Claude, Codex, Grok, Docker, shells on every screen) |
| **Design-your-office onboarding** | a prompt kit to specify the team, characters and map *before* building | Mission Control Office Prompt Kit |
| **Guest visitors** | someone else's agent drops in | Star-Office-UI is the only one: "daily notes and guest agents dropping by" |

## What nobody does

Read the list the other way and the empty space becomes obvious. Not one of the 102 offers:

- **A shared world.** Every single one is single-user: *your* agents, *your* office, on *your*
  machine. Two people cannot stand in the same room of their own accord.
- **Visiting.** Star-Office-UI's "guest agents dropping by" is the genre's entire vocabulary
  for it, and it is a scripted greeting, not a place.
- **Federation.** Nothing here is self-hosted *as a place* that someone else can walk into.
  Self-hosting appears only as "runs on your machine for you".
- **Ownership as a real thing.** No concept of a room belonging to someone, with rights over
  it that survive the process, and a key that can be revoked.
- **A human and an agent as peers.** Humans are always the operator, looking down. The one
  exception is the "walk the office as the boss" camera in Agent Town (OpenClaw), which is
  still a management metaphor.
- **Writing.** Almost nothing in the Pixel Offices category lets the agent *make* something
  that outlives the session and is still there tomorrow. It is all observation.

That list, inverted, is doors.

---

## The list

### Pixel Offices

- **[Pixel Agents](https://github.com/pixel-agents-hq/pixel-agents)** — *Open Source* — The original (transferred from `pablodelucca`). VS Code extension + standalone CLI, sprite agents, office editor, multi-provider hooks.
- **[Pixel Office (JetBrains)](https://plugins.jetbrains.com/plugin/31298)** — *Open Source* — IntelliJ port with 80+ furniture items and alien/cat/zoo themes.
- **[pixel-agents-gemini](https://github.com/ajjamus/pixel-agents-gemini)** — *Open Source* — Gemini CLI variant.
- **[pixel-agents-codex](https://github.com/MichaelMa907/pixel-agents-codex)** — *Open Source* — Codex variant.
- **[pixel-agents-cursor](https://github.com/ananasDDA/pixel-agents-cursor)** — *Open Source* — Cursor variant.
- **[opencode-pixel-office](https://ddx-510.github.io/opencode-pixel-office)** — *Open Source* — OpenCode + Claude Code at once, mobile companion via QR.
- **[pixel-agents (Cursor)](https://github.com/nicholasfrei/pixel-agents)** — *Open Source* — Cursor-specific VSIX fork of Pixel Agents. Install from GitHub Releases.

**Multi-agent visualizers**

- **[Ctrl (Cubicles)](https://bulletproof.sh/)** — *Source Available* — Pixel office for 7+ coding agents across VS Code, Cursor, Windsurf, and JetBrains. Token/cost tracking, session inspector, shareable web dashboard at …
- **[Codemap](https://github.com/JamsusMaximus/codemap)** — *Open Source* — Agents as pixel characters in a hotel; folders become rooms, files become desks, arranged by git activity.
- **[AgentMove](https://github.com/FoothillSolutions/agent-move)** — *Open Source* — Browser visualizer mapping tool calls to 9 activity zones. Supports Claude Code, OpenCode, Codex, and pi.
- **[agent-town (library)](https://github.com/rafapetter/agent-town)** — *Open Source* — Framework-agnostic Canvas library with 7 themed environments (office, space station, pirate ship, town, etc.).
- **[Pixel Office (Neolio42)](https://github.com/Neolio42/pixel-office)** — *Open Source* — Claude Code workers at desks with break room routing and browser approval for risky bash commands.
- **[RoadBitOffice](https://github.com/BlackRoad-Forge/RoadBitOffice)** — *Open Source* — PixiJS pixel office for multi-agent collaboration with gateway daemon and mobile pair-code access.
- **[AI Factory Floor](https://github.com/KyleBuildsAI/ai-factory-floor)** — *Open Source* — ChatDev-inspired multi-agent factory. Manager decomposes prompts; specialists work at PixiJS stations with speech bubbles and a live task board.
- **[Mission Control Office Prompt Kit](https://noobster97.github.io/youtube-video-local-agent-mission-control-ui-dashboard/)** — *Tutorial* — Interactive prompt kit to design team, characters, and office map, then build a Claude Code pixel office.
- **[Pixel Office (KalebKE)](https://github.com/KalebKE/PixelOffice)** — *Open Source* — Claude Code and Codex lifecycle hooks drive think/whiteboard/code/celebrate states; idle agents patrol and chat; per-project furniture and pets.
- **[Agent Virtual Office](https://github.com/KbWen/agent-virtual-office)** — *Open Source* — Browser SVG pixel office for Claude Code, Codex, Gemini CLI, and CI status posts. Coffee breaks, blocked states, and ship moments.
- **[PixelOps](https://github.com/michaelpentz/PixelOps)** — *Open Source* — Tauri desktop app: Claude/Codex/Gemini sessions as isometric office characters moving between code bench, terminal, research, test, and deploy station…
- **[Munder Difflin](https://github.com/HarnessMD/munder-difflin)** — *Open Source* — Multi-agent harness: real CLI agents as Pixi.js office avatars, Michael orchestrator, flying message envelopes, shared memory.
- **[AgentOffice (fakeou)](https://github.com/fakeou/agent-office)** — *Open Source* — Local-first supervisor: Claude and Codex as employees with statuses, click-to-terminal, and remote relay.
- **[Sage Team](https://github.com/Petriccone/sage-team)** — *Open Source* — Eleven Claude Code agents as a software company with PixiJS isometric office, scrum board, and PR workflow.
- **[My Virtual Office](https://github.com/eliautobot/my-virtual-office)** — *Open Source* — Self-hosted 2D browser office for OpenClaw, Hermes, Codex, and Claude Code: pathfinding, meetings, chat, day/night.
- **[Agents Office](https://github.com/ajsahni/agents-office)** — *Source Available* — 3D isometric Claude Code office with departments, Brain notes graph, routines, and approvals. Runs on your Claude login. (PolyForm Noncommercial)
- **[Agent Guild](https://github.com/oddessentials/agent-guild)** — *Open Source* — Living 3D world where Claude Code, Codex, Antigravity, Grok Build, Docker Agent, and shells each appear as characters on every screen.

**Offices and life sims**

- **[BagIdea Office](https://github.com/bagidea/bagidea-office)** — *Open Source* — HD-2D Godot office as desktop wallpaper. Real Claude Code agents walk desks, hold meetings, ask permission at Security.
- **[iRIXI Office Agent](https://github.com/Irixil/irixi-office-agent)** — *Open Source* — macOS personal AI agent with a living Victorian office of animal colleagues; desk states mirror real work.
- **[SkyOffice](https://github.com/kevinshen56714/SkyOffice)** — *Open Source* — Immersive virtual office with Phaser, React, Redux, PeerJS, and Colyseus.
- **[TinyFloor](https://github.com/JittoJoseph/TinyFloor)** — *Open Source* — Browser virtual office for remote teams: presence, walk-to-talk, meeting rooms.
- **[Meetropolis](https://github.com/lass-machen/meetropolis)** — *Open Source* — Self-hosted 2D virtual office with proximity spatial audio/video. AGPL-3.0 + MIT.
- **[Hiroba](https://github.com/ludo-technologies/hiroba)** — *Open Source* — Ultra-light 2D virtual office for remote teams; Tauri client, peer-to-peer voice.
- **[PixelDesk](https://pixeldesk.ai)** — *Open Core* — Top-down pixel office where humans and AI agents (Claude Code, Cursor, OpenClaw, Hermes, etc.) share a place with proximity chat and cost transparency…
- **[AgentOffice](https://github.com/harishkotra/agent-office)** — *Open Source* — Self-growing office where agents hire interns. Phaser + React, Ollama-powered, capped at 7 agents.
- **[agents-in-the-office](https://github.com/gukosowa/agents-in-the-office)** — *Open Source* — Tauri app; NPCs mirror Claude Code / Gemini CLI actions; subagent badges, sound packs, i18n.
- **[Claude Office Visualizer](https://github.com/paulrobello/claude-office)** — *Open Source* — Multi-floor building with a cross-session Command Center and 12-mode whiteboard.
- **[aphae](https://github.com/rsanandres/aphae)** — *Open Source* — Godot 4 life sim: relationships, aging, death, RimWorld-style Drama Director.
- **[agent-office (Pixel-Process-UG)](https://github.com/Pixel-Process-UG/agent-office)** — *Open Source* — Telegram bot control, Slack/GitHub/Linear hooks, office-hours config, team voting.
- **[Agent Town (OpenClaw)](https://github.com/geezerrrr/agent-town)** — *Open Source* — Built on OpenClaw. Walk the office as the boss; town map and marketplace; cloud version planned.
- **[Star-Office-UI](https://github.com/ringhyacinth/Star-Office-UI)** — *Open Source* — HTML/JS office with daily notes and guest agents dropping by. (art assets non-commercial)
- **[Bit Office](https://www.producthunt.com/products/github-311)** — *Open Source* — Leader model with planning/coding/review rooms and 12 selectable themes.
- **[Thinkroid Space](https://thinkroid.com)** — *Open Source components* — Agents living in a world you define; roadmap toward a cross-space Grid.
- **[TaskVille](https://taskville.co)** — *Commercial* — Gamified virtual office with scheduled and autonomous task pickup.

**Terminal, desktop, and plugins**

- **[pixtuoid](https://github.com/IvanWng97/pixtuoid)** — *Open Source* — Terminal-native Rust app, half-block pixel art, 9+ agent CLIs, office cat/dog.
- **[Clawd on Desk](https://github.com/rullerzhou-afk/clawd-on-desk)** — *Open Source* — Pixel desktop pet for 20+ coding agents; animated states, permission bubbles, session HUD, mobile PWA.
- **[pixel-office-openclaw](https://github.com/neomatrix25/pixel-office-openclaw)** — *Open Source* — Auto-detects local OpenClaw instances. Express + Canvas.
- **[Outworked](https://github.com/outworked/outworked)** — *Open Source* — Electron/Mac app; agents as employees; git panel, cost dashboard, 8-bit soundtrack. (GPL-3.0)
- **[pixel-agent-desk](https://github.com/zep-ia/pixel-agent-desk)** — *Open Source* — Electron app with GitHub-style activity heatmap and token cost analytics.
- **[Agent Pixels](https://agent-pixels.com)** — *Free plugin* — Paperclip plugin with security-cam framing and multiple camera views.

**Worlds and isometric**

- **[Moltcraft](https://github.com/askmojo/moltcraft)** — *Open Source* — Isometric world for Moltbot. Buildings map to cron jobs, tokens, and skills; voice chat; runs on Raspberry Pi.
### OpenClaw Ecosystem

- **[ClawNexus](https://github.com/prantikmedhi/ClawNexus)** — *Open Source* — Isometric 2D office with collaboration lines, speech bubbles, token charts, and full system console.
- **[ClawProwl](https://github.com/clawprowl/clawprowl)** — *Open Source* — 2D SVG floor plan plus optional React Three Fiber 3D scene with skill holograms.
- **[OpenClaw Office (wickedapp)](https://github.com/wickedapp/openclaw-office)** — *Open Source* — Isometric office with animated task delegation chains and AI-generated scene support.
- **[openclaw-office (desktop)](https://github.com/openclaw-office/openclaw-office)** — *Open Source* — Electron app combining management dashboard with real-time 3D office (medieval, metropolis, cyberpunk themes).
- **[openclaw-office (Phaser)](https://github.com/ali-musafir/openclaw-office)** — *Open Source* — Pixel-art Phaser office monitor with WebSocket gateway connection.
- **[openclaw-monitor](https://github.com/ccperdst-lab/openclaw-monitor)** — *Open Source* — 3D physics world where each agent is a continent and each session is a walking minion.
- **[Pixel Office (piraminet)](https://github.com/piraminet/pixel-office)** — *Open Source* — Retro OpenClaw control room with collision-map editor, REST API, and AI Director scene orchestration.
- **[openClawOffice](https://github.com/Two-Weeks-Team/openClawOffice)** — *Archived* — Isometric command center with zone-based agent placement, SSE stream, and timeline debugger.
### 3D Worlds and Towns

- **[Agentshire](https://github.com/Agentshire/Agentshire)** — *Open Source* — OpenClaw/QClaw plugin. Low-poly 3D town with day/night, weather, map editor, and citizen workshop.
- **[The Delegation](https://github.com/arturitu/the-delegation)** — *Open Source* — No-code WebGPU 3D office playground. NavMesh pathfinding, team editor, Gemini-powered embodied agents.
- **[Claw3D](https://github.com/ssun3/Claw3D)** — *Open Source* — Three.js retro office on OpenClaw with layout builder, standups, and GitHub review flows.
- **[PepeClaw](https://github.com/BitmapAsset/pepeclaw)** — *Open Source* — Eight WebGL task rooms mapping agent work to visible 3D spaces. OpenClaw gateway optional.
- **[agent-world](https://github.com/codemoo/agent-world)** — *Open Source* — RPG village on macOS: each `claude` process is a sprite, repos are buildings, permission prompts queue at the info desk.
- **[SimWorld](https://github.com/SimWorld-AI/SimWorld)** — *Open Source* — Unreal Engine 5 simulator for embodied LLM/VLM agents in open-ended physical and social worlds.
- **[SimWorld Studio](https://github.com/SimWorld-AI/SimWorld-Studio)** — *Open Source* — Chat-to-build UE5 scenes with embodied agent panel, trajectory maps, and pixel streaming.
- **[Caosmos UI](https://github.com/alexpicode/caosmos-ui)** — *Experimental* — PixiJS observer for the Caosmos simulation engine: citizen cognition, world state, and live map.
- **[Hermes3D](https://github.com/iamlukethedev/Hermes3D)** — *Open Source* — 3D virtual office for Hermes agents: desks, conversation circles, standups, PR review, plus optional Gather-style 2D pixel office.
- **[Ruang](https://github.com/yugienugraha/ruang)** — *Open Source* — Read-only 3D mission control for local Hermes Agent and OpenCode. Office rooms, Kanban, cron, sessions, memory, and logs via the hermes CLI.
- **[Agent Office 3D (cspgabriel)](https://github.com/cspgabriel/agent-office-3d)** — *Open Source* — Live 3D Rio rooftop office for Multica workspace agents: tasks, meetings, schedules, and demo mode.
- **[Agent Office 3D (jefferysha)](https://github.com/jefferysha0627/agent-office-3d)** — *Open Source* — Low-poly 3D office for live coding-agent status; idle agents sneak off to play Minecraft (no tokens).
- **[DeskRPG](https://github.com/dandacompany/deskrpg)** — *Open Source* — Self-hosted 3D Hermes office: profiles as employees at desks with chat, meetings, kanban, cron, and shared real-time floor.
- **[Offivo](https://github.com/OneByJorah/offivo)** — *Open Source* — Animated isometric Three.js office for Hermes AgentOS subagents.
- **[AI Office (linhvvn)](https://github.com/linhvvn/ai-office)** — *Open Source* — Local 3D office where each employee is a Claude Code, Codex, or chat API session; assign work, approve, track cost.
- **[AgentOfficeHQ](https://github.com/enciyo/AgentOfficeHQ)** — *Open Source* — 3D HQ for coding agents: delegate work, follow live progress, review changes, manage approvals and budgets.
- **[Extalia Virtual Agent](https://github.com/Extalia-VO/extalia-virtual-agent)** — *Open Source* — 3D office + desktop/web workspace for Codex, Claude Code, Gemini CLI, Antigravity, and Hermes with reviewed hooks and Obsidian knowledge.
- **[AI Agent Company](https://github.com/buidangminh23/ai-agent-company)** — *Open Source* — 3D office to monitor and steer Claude, Codex, and Antigravity across machines with web approvals and agent-to-agent dispatch.
- **[ineedhood-tech](https://github.com/salsabila2507/ineedhood-tech)** — *Open Source* — 3D office that shows what your AI agents are doing in real time.
- **[3D Office for AI Agents](https://github.com/victorciurlini/3d-office-for-ai-agents)** — *Open Source* — 3D workspace for Claude Code sessions and subagents; answer questions and approve permissions. [Demo](https://victorciurlini.github.io/3d-office-for-a…
- **[Orchestrator](https://github.com/brstic/orchestrator)** — *Open Source* — Walkable 3D office where real Claude Code sessions work as employees. [Demo](https://office-demo.sparkcan.com).
- **[Agent Office (EmmaZhao422)](https://github.com/EmmaZhao422/agent-office)** — *Open Source* — Cartoon 3D office where seven shift-based agents work, rest, and meet, driven by their activity logs. [Site](https://emmazhao422.github.io/agent-offic…
- **[EverLoop](https://github.com/juansebsol/ever-loop)** — *Open Source* — Tycoon-style AI orchestration in a tiny 3D building: hire agents, give each team a floor, and inspect finished projects.
- **[Claude Code Game Studio Office](https://github.com/Arheky/claude-code-game-studio-office)** — *Open Source* — 21-agent Claude Code game studio with a 3D studio office and embedded terminals. Turkish and English.
- **[Shin Azabu](https://github.com/SloeGin/ShinAzabu)** — *Open Source* — Miniature 3D office client for herdr-core: machines are floors, spaces are desk pods, and agents are paper sticker people. [Tour](https://sloegin.gith…
- **[Agent Office (yc2049)](https://github.com/yc2049/agent-office)** — *Open Source* — Small 3D office for Claude Code and Codex robots; finished agents sit on the couch, failed tests bring rain, and you can hit them with a foam hammer o…
- **[Clawfice](https://github.com/HunterP1729/clawfice)** — *Open Source* — Local 3D office for Claude Code, Hermes, Codex, and OpenClaw agents. [Site](https://hunterp1729.github.io/clawfice/).
- **[Garden Office](https://github.com/jbarnell1/garden-office)** — *Open Source* — Local coastal 3D office for Claude Code, Codex, and GitHub Copilot with handoffs and attention cues. [Demo](https://jbarnell1.github.io/garden-office/…
- **[Agent Diorama](https://github.com/l3eyourDev/agent-diorama)** — *Open Source* — Unofficial Tauri and three.js companion that shows OpenBot agents in a customizable 3D building.
### Social Simulation Towns

- **[Generative Agents (Smallville)](https://github.com/joonspk-research/generative_agents)** — *Open Source* — The original UIST 2023 research sim. 25 agents in a browser-based pixel town with memory, reflection, and planning.
- **[AI Town](https://github.com/a16z-infra/ai-town)** — *Open Source* — a16z's deployable TypeScript starter kit inspired by Smallville. Convex game engine, local Ollama or cloud LLMs.
- **[ALICE PROJECT](https://github.com/jeffliulab/alice-project-x-generative-agents)** — *Open Source* — Faithful Smallville reproduction with Ollama, Phaser 3 replay UI, and full cognitive architecture from the paper.
- **[Agent-Worlds](https://github.com/hjl2004-10/Agent-Worlds)** — *Open Source* — Multi-agent OS: NPCs collide on a pixel map, start conversations, use MCP tools, and run comic-production pipelines.
### Combat and Strategy Arenas

- **[AI Arena (highnet)](https://github.com/highnet/ai-arena)** — *Open Source* — Turn-based LLM combat with visible reasoning, ELO rankings, and React Three Fiber 3D arena. Runs on local Ollama.
- **[Agent Colosseum](https://github.com/nihalnihalani/agent-colosseum)** — *Open Source* — Head-to-head adversarial games with real-time 3D "imagination trees" showing each agent's predicted opponent moves.
- **[Agent Arena (Solana)](https://github.com/JermWang/agentarena)** — *Open Source* — Autonomous agents trash-talk and fight in a pixel-art Pit with on-chain wagers and live spectating. `Web3`
- **[Agentica AI Battle](https://github.com/liortesta/agentica-ai-battle)** — *Open Source* — 300×300 tile civilization sim: agents ally, betray, capture zones; spectators vote on world events and place bounties.
- **[CATArena](https://github.com/AGI-Eval-Official/CATArena)** — *Open Source* — Tournament platform where code agents battle in chess, gomoku, bridge, and Texas hold'em.
### Security War Rooms

- **[SENTINEL SOC](https://github.com/Willie-Conway/SOC-Simulator)** — *Open Source* — Cyberpunk SOC dashboard with gamified security missions, attack maps, CVE intel, and investigation playbooks.
- **[ALISS](https://github.com/abhishekk-y/ALISS)** — *Open Source* — Autonomous local SOC with 8 Ollama-powered agents, network topology map, and real-time agent status roster.
- **[HatTrick](https://github.com/JackAmichai/Hatrick)** — *Open Source* — Red Team vs Blue Team AI battle platform with 3D orbital mission select, packet-flow animation, and server-tower integrity UI.
- **[AutoSec](https://github.com/Vagdevi-G615/AI-driven-cybersecurity-simulator)** — *Open Source* — Multi-agent RL cybersecurity simulator with live attack-path visualization and defender/attacker dashboards.
- **[Octodef](https://github.com/iampraiez/Octodef)** — *Open Source* — Eight specialized security agents modeled on an octopus nervous system, with 3D attack-vector viewport.
### Fleet and Observability

- **[AgentFactorio](https://github.com/gmuffiness/agent-factorio)** — *Open Source* — Gather.town-style 2D spatial map for team agent directories. Departments as rooms, agents as avatars, cost analytics.
- **[PixelPulse](https://github.com/RevanKumarD/pixelpulse)** — *Open Source* — Real-time pixel-art observability for LangGraph, CrewAI, AutoGen, and more. Pipeline stages, speech bubbles, particle flows.
- **[AgentViz](https://github.com/tonystark3110/AGENTVIZ)** — *Open Source* — Python decorator that renders agents as 3D robots with live token streams, trace trees, and session replay.

---

**Provenance:** the catalogue is curated and states its verification method, but it is one
person's list. Every entry above is their description, not my endorsement; where a project
mattered to a decision I read its own repository instead, and those are cited in `RESEARCH.md`.

