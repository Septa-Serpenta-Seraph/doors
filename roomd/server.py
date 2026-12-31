"""
doors / roomd — simulates exactly one room and nothing else.

Design rule this file obeys: roomd knows nothing about other rooms, about the
world directory, or about whether it is running on the same machine as the
client. It is reached by URL, always, including when everything is local.

Run:  uvicorn roomd.server:app --host 0.0.0.0 --port 8787
Env:  DOORS_AGENT_TOKEN   token an agent must present to enter as kind="agent"
      DOORS_NAME          this room's display name
"""
from __future__ import annotations

import asyncio
import json
import os
import pathlib
import secrets
import time

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROOM_PATH = ROOT / "roomd" / "room.json"
AGENT_TOKEN = os.environ.get("DOORS_AGENT_TOKEN", "dev-agent-token")
TICK = 1 / 12.0          # broadcast ceiling for movement, seconds
MAX_SAY = 240            # characters in one chat line
MAX_SCREEN_LINES = 14    # an agent's screen holds a readable amount, not a log dump

ROOM = json.loads(ROOM_PATH.read_text(encoding="utf-8"))
ROWS: list[str] = ROOM["rows"]
W, H = ROOM["size"]
SOLID = set(ROOM["solid"])
PROPS = ROOM.get("props", [])

# prop footprints are solid too: you do not walk through the desk
BLOCKED = set()
for p in PROPS:
    if p.get("solid", True):
        for dx in range(p.get("w", 1)):
            for dy in range(p.get("h", 1)):
                BLOCKED.add((p["x"] + dx, p["y"] + dy))


def walkable(x: float, y: float) -> bool:
    ix, iy = int(x), int(y)
    if ix < 0 or iy < 0 or ix >= W or iy >= H:
        return False
    if ROWS[iy][ix] in SOLID:
        return False
    return (ix, iy) not in BLOCKED


app = FastAPI(title="doors / roomd", version="0.1.0")

residents: dict[str, dict] = {}
sockets: dict[str, WebSocket] = {}     # kept apart: residents must stay JSON-serialisable
screens: dict[str, dict] = {}
_lock = asyncio.Lock()


def snap(you: dict | None = None) -> dict:
    d = {
        "t": "snap",
        "room": ROOM,
        "residents": list(residents.values()),
        "screens": list(screens.values()),
        "server_time": time.time(),
    }
    if you:
        d["you"] = you          # without this the client cannot tell itself apart
    return d


async def broadcast(msg: dict, skip: str | None = None) -> None:
    dead = []
    payload = json.dumps(msg)
    for rid in list(residents.keys()):
        if rid == skip:
            continue
        sock = sockets.get(rid)
        if sock is None:
            continue
        try:
            await sock.send_text(payload)
        except Exception:
            dead.append(rid)
    for rid in dead:
        residents.pop(rid, None)
        sockets.pop(rid, None)


@app.get("/healthz")
async def healthz():
    return {"ok": True, "room": ROOM["id"], "residents": len(residents)}


@app.get("/api/room")
async def api_room():
    return JSONResponse(ROOM)


@app.get("/")
async def index():
    return FileResponse(ROOT / "client" / "index.html")


@app.get("/client/{path:path}")
async def client_files(path: str):
    target = (ROOT / "client" / path).resolve()
    if not str(target).startswith(str(ROOT / "client")):
        return JSONResponse({"error": "nope"}, status_code=404)
    if not target.is_file():
        return JSONResponse({"error": "not found"}, status_code=404)
    return FileResponse(target)


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    try:
        hello = json.loads(await asyncio.wait_for(ws.receive_text(), timeout=10))
    except Exception:
        await ws.close(code=4000)
        return

    kind = "agent" if hello.get("kind") == "agent" else "human"
    if kind == "agent" and hello.get("token") != AGENT_TOKEN:
        # An agent that cannot prove an owner key never enters. This is the
        # trust rule from the brief, enforced at the door and not in the UI.
        await ws.send_text(json.dumps({"t": "denied", "why": "agent token required"}))
        await ws.close(code=4003)
        return

    rid = secrets.token_hex(4)
    sx, sy = ROOM["spawn"]
    async with _lock:
        residents[rid] = {
            "id": rid,
            "name": (hello.get("name") or "someone")[:24],
            "kind": kind,
            "avatar": hello.get("avatar") or {"body": 0, "hair": 0, "shirt": "#7ac7a0"},
            "x": sx, "y": sy, "dir": 2, "saying": "", "said_at": 0.0,
        }
        sockets[rid] = ws
    await ws.send_text(json.dumps(snap({"id": rid, "x": sx, "y": sy})))
    await broadcast({"t": "spawn", "id": rid, "who": residents[rid]}, skip=rid)

    last_pos = 0.0
    try:
        while True:
            raw = await ws.receive_text()
            try:
                msg = json.loads(raw)
            except Exception:
                continue
            t = msg.get("t")
            me = residents.get(rid)
            if me is None:
                break

            if t == "pos":
                now = time.monotonic()
                if now - last_pos < TICK:
                    continue
                last_pos = now
                nx, ny = float(msg.get("x", me["x"])), float(msg.get("y", me["y"]))
                if walkable(nx, ny):
                    me["x"], me["y"] = nx, ny
                else:
                    # tell only the mover, so it can snap back without a broadcast storm
                    await ws.send_text(json.dumps({"t": "correct", "x": me["x"], "y": me["y"]}))
                me["dir"] = int(msg.get("dir", me["dir"])) % 8
                await broadcast({"t": "pos", "id": rid, "x": me["x"], "y": me["y"],
                                 "dir": me["dir"], "t0": me["x"] * 0 + now}, skip=rid)

            elif t == "say":
                text = str(msg.get("text", ""))[:MAX_SAY].strip()
                if not text:
                    continue
                me["saying"] = text
                me["said_at"] = time.time()
                await broadcast({"t": "say", "id": rid, "name": me["name"],
                                 "kind": me["kind"], "text": text})

            elif t == "emote":
                await broadcast({"t": "emote", "id": rid, "id_": msg.get("id", "wave")})

            elif t == "screen":
                if me["kind"] != "agent":
                    continue                      # humans cannot paint the CRT
                sid = str(msg.get("id", f"{rid}-screen"))[:32]
                lines = [str(s)[:120] for s in (msg.get("lines") or [])][-MAX_SCREEN_LINES:]
                screens[sid] = {"id": sid, "owner": rid, "at": time.time(),
                                "kind": msg.get("kind", "lines"),
                                "title": str(msg.get("title", ""))[:60],
                                "lines": lines}
                await broadcast({"t": "screen", **screens[sid]})

    except WebSocketDisconnect:
        pass
    finally:
        async with _lock:
            residents.pop(rid, None)
            sockets.pop(rid, None)
            for sid in [s for s, v in screens.items() if v["owner"] == rid]:
                screens.pop(sid, None)
        await broadcast({"t": "leave", "id": rid})
