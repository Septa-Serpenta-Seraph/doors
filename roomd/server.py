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
import hashlib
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
NEAR = float(ROOM.get("near", 2.2))    # how far a voice carries, in tiles
REACH = float(ROOM.get("reach", 1.6))  # how close you must stand to touch a prop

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


def prop_by_id(pid: str) -> dict | None:
    for p in PROPS:
        if p.get("id") == pid:
            return p
    return None


def prop_verbs(p: dict) -> list[dict]:
    """Normalise a prop's verbs: either bare strings, or {verb,label} pairs."""
    out = []
    for v in (p.get("verbs") or []):
        if isinstance(v, dict) and v.get("verb"):
            out.append({"verb": v["verb"], "label": v.get("label") or v["verb"]})
        elif isinstance(v, str):
            out.append({"verb": v, "label": (p.get("labels") or {}).get(v, v)})
    return out


def within_reach(p: dict, x: float, y: float) -> bool:
    cx = p["x"] + (p.get("w", 1) - 1) / 2
    cy = p["y"] + (p.get("h", 1) - 1) / 2
    return (cx - x) ** 2 + (cy - y) ** 2 <= REACH * REACH


async def use_verb(rid: str, me: dict, msg: dict) -> dict:
    """A room declares what may be done in it, and the server is what does it.

    The verb has to exist on that prop, and you have to be standing at it. A button the
    client chose to show is not permission — which is the same rule as everywhere else
    here: the room decides, and the interface only asks.
    """
    pid = str(msg.get("prop") or "")[:32]
    verb = str(msg.get("verb") or "")[:24]
    p = prop_by_id(pid)
    if p is None:
        return {"t": "nope", "why": "there is no such thing here"}
    if verb not in [v["verb"] for v in prop_verbs(p)]:
        return {"t": "nope", "why": f"you cannot {verb} the {pid}"}
    if not within_reach(p, me["x"], me["y"]):
        return {"t": "nope", "why": "you are not close enough"}

    if pid == "guestbook" and verb == "sign":
        text = str(msg.get("text") or "")[:120].strip()
        if not text:
            return {"t": "nope", "why": "a signed book needs a line in it"}
        rec = record("note", id=rid, name=me["name"], who=me["kind"], text=text)
        total = len([r for r in log if r["kind"] == "note"])
        await broadcast({"t": "note", "name": me["name"], "who": me["kind"],
                         "text": text, "at": rec["t"], "count": total})
        return {"t": "signed", "text": text, "count": total}

    if pid == "guestbook" and verb == "read":
        return {"t": "book", "notes": notes(BOOK), "count": len([r for r in log if r["kind"] == "note"])}

    return {"t": "nope", "why": "nothing happens"}


app = FastAPI(title="doors / roomd", version="0.01")

residents: dict[str, dict] = {}
sockets: dict[str, WebSocket] = {}     # kept apart: residents must stay JSON-serialisable
screens: dict[str, dict] = {}
_lock = asyncio.Lock()

# ---------------------------------------------------------------------------
# the log — the room's memory, and later the room's proof
#
# Append-only, and every entry commits to the one before it: each record carries
# the hash of its predecessor and a hash of itself, so a room's past cannot be
# quietly rewritten by whoever happens to be hosting it. nha-mmo does exactly
# this to every simulation tick; it costs almost nothing and it is the difference
# between history and hearsay.
#
# RAM is bounded on purpose. Adora's constraint: a basic room must stay cheap
# enough to host on a phone, so there is no database, no LLM call, and no
# unbounded growth. Persistence writes this to a file; the file is the archive.
# ---------------------------------------------------------------------------
log: list[dict] = []
LOG_LIMIT = 600           # in memory; the durable file may grow without bound
HISTORY = 60              # how much of the log a new arrival is handed
BOOK = 12                 # how much of the guest book is shown at once
STATE_DIR = pathlib.Path(os.environ.get("DOORS_STATE_DIR") or (ROOT / "roomd" / "state"))
LOG_PATH = STATE_DIR / f"{ROOM['id']}.jsonl"
_disk_ok = True           # a read-only disk degrades to memory; it does not kill the room


def _hash(rec: dict) -> str:
    body = {k: v for k, v in rec.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _load_log() -> None:
    """The archive is a file.

    A room that forgets its guests overnight is a demo, not a place, so the guest book
    forced this early: the first feature with real continuity value could not pass the
    repository's own test ("does it leave a mark?") while living only in RAM.

    Append-only JSONL, one record per line, no database and no daemon — which is what
    keeps a room hostable on a phone. The in-memory list stays a bounded *window*; the
    file is the whole past.
    """
    global log
    if not LOG_PATH.exists():
        return
    rows = []
    for line in LOG_PATH.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            continue                # a torn last line is not a reason to forget everything
    log = rows[-LOG_LIMIT:]


def record(kind: str, **fields) -> dict:
    """one thing happened. append it, chained to what came before, and write it down."""
    global _disk_ok
    rec = {"seq": (log[-1]["seq"] + 1) if log else 1, "t": time.time(), "kind": kind, **fields}
    rec["prev"] = log[-1]["hash"] if log else "0" * 64
    rec["hash"] = _hash(rec)
    log.append(rec)
    if len(log) > LOG_LIMIT:
        del log[:len(log) - LOG_LIMIT]      # the chain inside the window stays intact
    try:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, separators=(",", ":")) + "\n")
    except OSError:
        _disk_ok = False                    # say so once in /healthz rather than fail loudly
    return rec


def verify_chain(records: list[dict] | None = None) -> bool:
    """true if every entry still commits to the one before it"""
    recs = records if records is not None else log
    prev = recs[0]["prev"] if recs else "0" * 64
    for r in recs:
        if r["prev"] != prev or _hash(r) != r["hash"]:
            return False
        prev = r["hash"]
    return True


def history() -> list[dict]:
    """the part of the log a person would read: who came, who left, who spoke"""
    return [r for r in log[-HISTORY:] if r["kind"] in ("join", "leave", "say")]


def notes(n: int = BOOK) -> list[dict]:
    """the guest book: what visitors chose to leave behind, oldest first"""
    return [r for r in log if r["kind"] == "note"][-n:]


_load_log()          # a room opens with its past already in the room


def snap(you: dict | None = None) -> dict:
    d = {
        "t": "snap",
        "room": ROOM,
        "residents": list(residents.values()),
        "screens": list(screens.values()),
        "history": history(),          # so you can read the room before you interrupt it
        "book": notes(),               # and so the guest book is on the wall where it hangs
        "book_count": len([r for r in log if r["kind"] == "note"]),
        "server_time": time.time(),
    }
    if you:
        d["you"] = you          # without this the client cannot tell itself apart
    return d


async def send_to_many(rids, msg: dict) -> None:
    """the one send path. every dead-socket cleanup happens here, once."""
    payload = json.dumps(msg)
    dead = []
    for rid in list(rids):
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


async def broadcast(msg: dict, skip: str | None = None) -> None:
    await send_to_many([r for r in residents.keys() if r != skip], msg)


def near_ids(x: float, y: float) -> list[str]:
    """Who can hear something said at (x, y)?

    The radius lives in the room document (`near`), because it is a property of the
    place rather than of the code — a ballroom and a confession booth do not have the
    same acoustics. Distance is plain Euclidean for now; walls do not muffle anything,
    which is a known gap rather than a design decision.
    """
    r = NEAR
    out = []
    for rid, o in residents.items():
        if (o["x"] - x) ** 2 + (o["y"] - y) ** 2 <= r * r:
            out.append(rid)
    return out


@app.get("/healthz")
async def healthz():
    return {"ok": True, "room": ROOM["id"], "residents": len(residents),
            "log": len(log), "disk": _disk_ok}


@app.get("/api/room")
async def api_room():
    return JSONResponse(ROOM)


@app.get("/guestbook")
async def api_guestbook(n: int = BOOK, verify: int = 0):
    """What visitors left behind. The whole point of a guest book is that it outlives you."""
    n = max(1, min(int(n), LOG_LIMIT))
    body = {"room": ROOM["id"], "count": len([r for r in log if r["kind"] == "note"]),
            "notes": notes(n)}
    if verify:
        body["chain_ok"] = verify_chain()
    return JSONResponse(body)


@app.get("/log")
async def api_log(n: int = 200, verify: int = 0):
    """The room's memory, and the means to check it hasn't been edited.

    A host that rewrites its own history has to re-hash every entry from the point
    of the edit onward, and anyone holding an earlier copy can prove it. That is the
    whole point of chaining: federation needs two hosts to be able to agree on the
    past without trusting each other.
    """
    n = max(1, min(int(n), LOG_LIMIT))
    body = {"room": ROOM["id"], "count": len(log), "tail": log[-n:]}
    if verify:
        body["chain_ok"] = verify_chain()
        body["head"] = log[0]["hash"] if log else None
    return JSONResponse(body)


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
    # logged after the snapshot, so an arrival reads what happened *before* them.
    # `who` not `kind`: `kind` is the record's own type and must not be shadowed
    # by the speaker's, or every entry loses its type and the history filter empties.
    record("join", id=rid, name=residents[rid]["name"], who=kind)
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

                # A word aimed at someone is delivered only to those standing close
                # enough to hear it. The server decides that, not the client: a whisper
                # the sender's browser chose not to display is not a whisper. Whoever is
                # in earshot overhears it, which is the point of a room.
                to = str(msg.get("to") or "")[:16] or None
                if to and to not in residents:
                    to = None                      # aimed at nobody: it is just a word
                if to:
                    audience = near_ids(me["x"], me["y"])
                    if to not in audience:
                        audience.append(to)        # the person addressed always hears it
                else:
                    audience = list(residents.keys())
                record("say", id=rid, name=me["name"], who=me["kind"], text=text,
                       to=(residents.get(to) or {}).get("name") if to else None,
                       heard=len(audience))
                await send_to_many(audience, {"t": "say", "id": rid, "name": me["name"],
                                              "kind": me["kind"], "text": text, "to": to})

            elif t == "use":
                await ws.send_text(json.dumps(await use_verb(rid, me, msg)))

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
                record("screen", id=rid, screen=sid, title=screens[sid]["title"])
                await broadcast({"t": "screen", **screens[sid]})

    except WebSocketDisconnect:
        pass
    finally:
        leaving = residents.get(rid)
        async with _lock:
            residents.pop(rid, None)
            sockets.pop(rid, None)
            for sid in [s for s, v in screens.items() if v["owner"] == rid]:
                screens.pop(sid, None)
        if leaving:
            record("leave", id=rid, name=leaving["name"], who=leaving["kind"])
        await broadcast({"t": "leave", "id": rid})
