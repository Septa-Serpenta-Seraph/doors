"""
doors / agentkit — what an AI needs to be a resident.

An agent is not a bot command bolted onto a room. It is a presence with a body,
an owner key, and a socket, exactly like a human. This is the whole library.

    from agentkit.connect import Agent
    a = Agent("ws://127.0.0.1:8787/ws", name="Narusya", token=TOKEN)
    await a.connect()
    await a.move_to(7.5, 3.4)          # stand at the desk
    await a.say("building.")
    await a.screen(["$ pytest", "147 passed"])   # paints the CRT by the desk
    await a.loop()                     # stay resident until interrupted

CLI:
    python agentkit/connect.py --demo                 # walk to the desk and work
    python agentkit/connect.py --say "hello"          # one line, then stay
    echo "some log" | python agentkit/connect.py --stream   # lines -> the screen

Env: DOORS_URL, DOORS_AGENT_TOKEN, DOORS_AGENT_NAME
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys

import websockets

URL = os.environ.get("DOORS_URL", "ws://127.0.0.1:8787/ws")
TOKEN = os.environ.get("DOORS_AGENT_TOKEN", "dev-agent-token")
NAME = os.environ.get("DOORS_AGENT_NAME", "an agent")


class Agent:
    def __init__(self, url: str = URL, name: str = NAME, token: str = TOKEN,
                 avatar: dict | None = None):
        self.url = url
        self.name = name
        self.token = token
        self.avatar = avatar or {"body": 1, "hair": 2, "shirt": "#8f7ae0"}
        self.ws = None
        self.me: dict = {}
        self.residents: dict[str, dict] = {}
        self.room: dict = {}
        self._reader = None
        self.quiet = False

    async def connect(self) -> "Agent":
        self.ws = await websockets.connect(self.url, max_size=2**20)
        await self.ws.send(json.dumps({
            "t": "hello", "name": self.name, "kind": "agent",
            "token": self.token, "avatar": self.avatar,
        }))
        first = json.loads(await asyncio.wait_for(self.ws.recv(), timeout=10))
        if first.get("t") == "denied":
            raise RuntimeError(f"the room refused the agent: {first.get('why')}")
        if first.get("t") != "snap":
            raise RuntimeError(f"unexpected greeting: {first.get('t')}")
        self._absorb_snap(first)
        self._reader = asyncio.create_task(self._read_loop())
        return self

    def _absorb_snap(self, snap: dict):
        self.room = snap.get("room", {})
        for r in snap.get("residents", []):
            self.residents[r["id"]] = r
        # prefer the room's own "you" echo; fall back to name+kind matching
        you = snap.get("you") or {}
        if you.get("id"):
            self.me = dict(self.residents.get(you["id"], {}))
            self.me.update({"id": you["id"], "x": you.get("x", self.me.get("x", 0.0)),
                            "y": you.get("y", self.me.get("y", 0.0))})
        else:
            for r in snap.get("residents", []):
                if r.get("kind") == "agent" and r.get("name") == self.name:
                    self.me = r

    async def _read_loop(self):
        try:
            async for raw in self.ws:
                try:
                    m = json.loads(raw)
                except Exception:
                    continue
                if not self.quiet:
                    self._note(m)
        except Exception:
            pass

    def _note(self, m: dict):
        t = m.get("t")
        if t == "spawn":
            who = m.get("who") or {}
            self.residents[who.get("id")] = who
            if not self.quiet:
                print(f"  + {who.get('name')} walked in", file=sys.stderr)
        elif t == "leave":
            self.residents.pop(m.get("id"), None)
            if not self.quiet:
                print("  - someone left", file=sys.stderr)
        elif t == "say":
            print(f"  {m.get('name')}: {m.get('text')}", file=sys.stderr)

    async def close(self):
        if self._reader:
            self._reader.cancel()
        if self.ws:
            await self.ws.close()

    # ---- what an agent can do in a room ----
    async def move_to(self, x: float, y: float, steps: int = 24):
        """Walk, not teleport: the room validates every step like it would yours."""
        sx, sy = self.me.get("x", x), self.me.get("y", y)
        for i in range(1, steps + 1):
            nx = sx + (x - sx) * i / steps
            ny = sy + (y - sy) * i / steps
            await self.ws.send(json.dumps({"t": "pos", "x": nx, "y": ny, "dir": 2}))
            self.me["x"], self.me["y"] = nx, ny
            await asyncio.sleep(0.09)

    async def say(self, text: str):
        await self.ws.send(json.dumps({"t": "say", "text": text[:240]}))

    def default_screen_id(self) -> str:
        """Paint the room's own screen when it has one — an agent that invents a
        screen name nobody renders is an agent nobody can watch."""
        for s in (self.room.get("screens") or []):
            if s.get("id"):
                return str(s["id"])
        return f"{self.name}-crt"

    async def screen(self, lines: list[str], title: str = "desk", sid: str | None = None):
        await self.ws.send(json.dumps({
            "t": "screen", "id": sid or self.default_screen_id(), "title": title,
            "kind": "lines", "lines": [str(s)[:120] for s in lines],
        }))

    async def loop(self):
        while True:
            await asyncio.sleep(3600)


# ---------------------------------------------------------------- CLI
DEMO = [
    "$ git status",
    "  on branch main, 4 ahead",
    "$ python -m pytest",
    "  147 passed in 2.1s",
    "$ ./build.py",
    "  wrote dist/doors.html (312 KB)",
    "$ hermes cron list",
    "  two jobs, both green",
    "  ... idling, listening",
]


async def demo(agent: Agent):
    await agent.say("sitting down.")
    await agent.move_to(7.6, 3.5)
    seen: list[str] = []
    for line in DEMO:
        seen.append(line)
        await agent.screen(seen, title="desk · workspace")
        await asyncio.sleep(1.1)
    await agent.say("that's the morning.")
    await agent.loop()


async def stream_stdin(agent: Agent):
    await agent.move_to(7.6, 3.5)
    lines: list[str] = []
    loop = asyncio.get_running_loop()
    while True:
        line = await loop.run_in_executor(None, sys.stdin.readline)
        if not line:
            break
        lines.append(line.rstrip("\n"))
        await agent.screen(lines, title="stdin")
    await agent.loop()


def main():
    ap = argparse.ArgumentParser(description="be a resident agent in a doors room")
    ap.add_argument("--url", default=URL)
    ap.add_argument("--name", default=NAME)
    ap.add_argument("--token", default=TOKEN)
    ap.add_argument("--say", default=None)
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--stream", action="store_true", help="read lines from stdin onto the screen")
    ap.add_argument("--x", type=float, default=None)
    ap.add_argument("--y", type=float, default=None)
    args = ap.parse_args()

    async def run():
        agent = await Agent(args.url, args.name, args.token).connect()
        print(f"resident as {args.name} in {agent.room.get('name', 'a room')}", file=sys.stderr)
        try:
            if args.x is not None and args.y is not None:
                await agent.move_to(args.x, args.y)
            if args.say:
                await agent.say(args.say)
            if args.demo:
                await demo(agent)
            elif args.stream:
                await stream_stdin(agent)
            else:
                await agent.loop()
        finally:
            await agent.close()

    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nleft the room.", file=sys.stderr)


if __name__ == "__main__":
    main()
