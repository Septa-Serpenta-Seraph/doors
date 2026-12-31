#!/usr/bin/env python3
"""
Smoke test for a room: does presence actually work?

Runs a real server, connects two humans and a (fake) agent, and asserts the things
a player would notice: that you see each other, that talk arrives, that walls stop
you, and that an agent cannot get in without an owner token.

    python3 tests/test_room.py            # exits non-zero on failure
"""
import asyncio
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
PORT = 8791          # 8765 is the phone bridge; do not squat on it
BASE = f"http://127.0.0.1:{PORT}"
WSURL = f"ws://127.0.0.1:{PORT}/ws"
TOKEN = "test-agent-token"

results: list[tuple[bool, str, str]] = []


def check(ok: bool, name: str, detail: str = ""):
    results.append((bool(ok), name, detail))
    print(("  PASS  " if ok else "  FAIL  ") + name + (f"   [{detail}]" if detail else ""))


def port_free(port: int) -> bool:
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) != 0


async def wait_for_server(timeout=25):
    t0 = time.time()
    async with httpx.AsyncClient() as c:
        while time.time() - t0 < timeout:
            try:
                r = await c.get(BASE + "/healthz", timeout=1.0)
                if r.status_code == 200:
                    return r.json()
            except Exception:
                pass
            await asyncio.sleep(0.25)
    raise RuntimeError("server never came up")


class Client:
    """A deliberately dumb client: it asserts nothing, it only records frames."""

    def __init__(self, name, kind="human", token=None):
        self.name, self.kind, self.token = name, kind, token
        self.ws = None
        self.frames: list[dict] = []
        self.you = None
        self.snap = None
        self.closed_code = None
        self._task = None

    async def open(self):
        import websockets
        self.ws = await websockets.connect(WSURL)
        await self.ws.send(json.dumps({"t": "hello", "name": self.name,
                                       "kind": self.kind, "token": self.token}))
        first = json.loads(await asyncio.wait_for(self.ws.recv(), timeout=5))
        self.frames.append(first)
        if first.get("t") == "snap":
            self.snap, self.you = first, (first.get("you") or {})
            self._task = asyncio.create_task(self._pump())
        return first

    async def _pump(self):
        try:
            async for raw in self.ws:
                self.frames.append(json.loads(raw))
        except Exception:
            pass

    async def send(self, **kw):
        await self.ws.send(json.dumps(kw))

    async def wait_for(self, pred, timeout=4.0):
        t0 = time.time()
        while time.time() - t0 < timeout:
            for f in reversed(self.frames):
                if pred(f):
                    return f
            await asyncio.sleep(0.05)
        return None

    async def close(self):
        if self._task:
            self._task.cancel()
        if self.ws:
            await self.ws.close()


async def main():
    if not port_free(PORT):
        print(f"port {PORT} is busy — stop whatever is on it first")
        return 2

    # The suite gets its own state directory, so running the tests never writes into a
    # real room's guest book, and so the restart check below has something to restart.
    import tempfile
    state = tempfile.mkdtemp(prefix="doors-test-")
    env = dict(os.environ, DOORS_AGENT_TOKEN=TOKEN, PYTHONPATH=str(ROOT),
               DOORS_STATE_DIR=state)

    def spawn_server():
        return subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "roomd.server:app",
             "--host", "127.0.0.1", "--port", str(PORT), "--log-level", "warning"],
            cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )

    def stop_server(p):
        p.terminate()
        try:
            p.wait(timeout=8)
        except subprocess.TimeoutExpired:
            p.kill()

    proc = spawn_server()
    try:
        health = await wait_for_server()
        check(health.get("ok") is True, "server answers /healthz", json.dumps(health))

        # --- a client can get the room ---
        a = Client("adora")
        first = await a.open()
        check(first.get("t") == "snap", "human receives a snapshot")
        room = (first.get("room") or {})
        check(room.get("id") == "parlour", "room is the parlour", room.get("id", ""))
        check("you" in first and first["you"].get("id"), "snapshot tells you which one is you",
              (first.get("you") or {}).get("id", "missing"))
        rows = room.get("rows") or []
        check(len(rows) == 16 and all(len(r) == 16 for r in rows),
              "room grid is 16x16 and every row is full length",
              f"{len(rows)} rows")
        check(isinstance(room.get("near"), (int, float)) and room["near"] > 0,
              "the room says how far a voice carries, and it is a property of the place",
              str(room.get("near")))

        # --- a second human sees the first ---
        b = Client("tyler")
        await b.open()
        names = [r.get("name") for r in ((b.snap or {}).get("residents") or [])]
        check("adora" in names, "a newcomer sees who is already in the room", str(names))

        # --- movement propagates, and movement is validated ---
        await asyncio.sleep(0.15)
        await a.send(t="pos", x=7.5, y=10.5, dir=2)
        pos = await b.wait_for(lambda f: f.get("t") == "pos" and f.get("x") == 7.5)
        check(pos is not None, "a position update reaches the other client",
              json.dumps(pos) if pos else "none")

        await asyncio.sleep(0.12)
        await a.send(t="pos", x=0.5, y=10.5, dir=2)          # wall tile
        corrected = await a.wait_for(lambda f: f.get("t") == "correct")
        check(corrected is not None, "the room refuses a step into a wall",
              "snapped back to %s,%s" % (corrected.get("x"), corrected.get("y")) if corrected else "no correction")

        # --- talk ---
        await a.send(t="say", text="hello from the parlour")
        said = await b.wait_for(lambda f: f.get("t") == "say" and "hello from" in (f.get("text") or ""))
        check(said is not None, "a chat line reaches the other client")

        # --- the room remembers ---
        late = Client("vesper")
        latefirst = await late.open()
        hist = (latefirst.get("history") or [])
        check(any(r.get("kind") == "say" and "hello from" in (r.get("text") or "") for r in hist),
              "someone arriving later can read what was said before they arrived",
              f"{len(hist)} lines of history")
        check(any(r.get("kind") == "join" for r in hist),
              "the history says who came and went, not only what was said",
              str([r.get("kind") for r in hist]))
        await late.close()

        async with httpx.AsyncClient() as c:
            lg = (await c.get(BASE + "/log", params={"n": 500, "verify": 1}, timeout=5)).json()
        check(lg.get("chain_ok") is True, "the room's log verifies end to end",
              f"{lg.get('count')} entries")
        check(len(lg.get("tail") or []) >= 4, "the log is readable at /log for anyone")

        # the guarantee behind the previous check: a rewritten past does not verify.
        # Pointed at a scratch state directory first, so an import in the test process
        # cannot append to a real room's log.
        import tempfile as _tf
        os.environ.setdefault("DOORS_STATE_DIR", _tf.mkdtemp(prefix="doors-test-scan-"))
        sys.path.insert(0, str(ROOT))
        import roomd.server as _srv
        _srv.record("say", id="x", name="t", who="human", text="honest")
        _srv.record("say", id="x", name="t", who="human", text="also honest")
        check(_srv.verify_chain() is True, "an untouched log verifies")
        _srv.log[-2]["text"] = "rewritten"
        check(_srv.verify_chain() is False, "an edited log fails to verify", "the rewrite was caught")

        # --- proximity: a word aimed at someone nearby is not heard across the room ---
        await asyncio.sleep(0.15)
        await a.send(t="pos", x=7.5, y=10.5, dir=2)
        await b.send(t="pos", x=8.0, y=10.5, dir=2)
        away = Client("faraway")
        await away.open()
        await away.send(t="pos", x=14.5, y=3.5, dir=2)
        await asyncio.sleep(0.5)

        await a.send(t="say", text="just between us", to=b.you["id"])
        heard = await b.wait_for(lambda f: f.get("t") == "say" and "just between" in (f.get("text") or ""))
        check(heard is not None, "someone standing nearby hears a word aimed at them")
        check((heard or {}).get("to") == b.you["id"], "the whisper names who it was for")
        missed = await away.wait_for(lambda f: f.get("t") == "say" and "just between" in (f.get("text") or ""),
                                     timeout=1.0)
        check(missed is None, "someone across the room does not hear it at all")

        async with httpx.AsyncClient() as c:
            lg = (await c.get(BASE + "/log", params={"n": 8}, timeout=5)).json()
        whisper = [r for r in lg["tail"] if "just between" in (r.get("text") or "")]
        check(bool(whisper) and whisper[0].get("to") == "tyler",
              "the room's log records who the whisper was for",
              json.dumps(whisper[0]) if whisper else "no log entry")
        check(bool(whisper) and whisper[0].get("heard") == 2,
              "the log records how many heard it — the speaker and the one addressed",
              str(whisper[0].get("heard")) if whisper else "no log entry")
        await away.close()

        # --- the guest book: a visitor leaves the first mark that outlives them ---
        check(any((p.get("verbs") or []) for p in (room.get("props") or [])),
              "the room declares what can be done in it, on the prop itself")
        check(isinstance(room.get("reach"), (int, float)),
              "the room says how close you must stand to use something", str(room.get("reach")))

        await asyncio.sleep(0.15)
        await a.send(t="pos", x=10.5, y=13.0, dir=2)       # beside the lectern at (10,14)
        await asyncio.sleep(0.3)
        await a.send(t="use", prop="guestbook", verb="sign", text="adora was here, first")
        signed = await a.wait_for(lambda f: f.get("t") in ("signed", "nope"), timeout=3)
        check((signed or {}).get("t") == "signed", "you can sign the guest book from beside it",
              json.dumps(signed))
        note = await b.wait_for(lambda f: f.get("t") == "note" and "was here" in (f.get("text") or ""))
        check(note is not None, "everyone in the room sees that the book was signed")

        latecomer = Client("latecomer")
        lfirst = await latecomer.open()
        check(((lfirst.get("book_count") or 0) >= 1), "the book was already there when they arrived",
              json.dumps((lfirst.get("book") or [])[-1:])[:120])
        check(((lfirst.get("book") or [{}])[-1].get("text", "")).startswith("adora was here"),
              "and it says what the last visitor wrote")
        await latecomer.send(t="pos", x=10.5, y=13.0, dir=2)   # you have to be at it to read it
        await asyncio.sleep(0.3)
        await latecomer.send(t="use", prop="guestbook", verb="read")
        book = await latecomer.wait_for(lambda f: f.get("t") == "book", timeout=3)
        check(book is not None and any("was here" in (n.get("text") or "") for n in (book.get("notes") or [])),
              "reading the book gives you its lines, not just a count",
              json.dumps(book)[:120] if book else "no book frame")
        await latecomer.close()

        # --- and the room refuses what it should refuse ---
        far_use = Client("meddler")
        await far_use.open()
        await far_use.send(t="pos", x=2.5, y=2.5, dir=2)
        await asyncio.sleep(0.3)
        await far_use.send(t="use", prop="guestbook", verb="sign", text="signed from across the room")
        refused = await far_use.wait_for(lambda f: f.get("t") == "nope", timeout=3)
        check(refused is not None, "you cannot sign the book from across the room",
              (refused or {}).get("why", "no refusal"))
        await asyncio.sleep(0.1)
        await far_use.send(t="pos", x=10.5, y=13.0, dir=2)
        await asyncio.sleep(0.3)
        await far_use.send(t="use", prop="guestbook", verb="burn", text="x")
        refused2 = await far_use.wait_for(lambda f: f.get("t") == "nope" and "burn" in (f.get("why") or ""),
                                          timeout=3)
        check(refused2 is not None, "the room refuses a verb the prop does not have",
              (refused2 or {}).get("why", "no refusal"))
        await far_use.close()

        # --- an agent without an owner token is turned away ---
        rogue = Client("rogue", kind="agent", token="not-the-token")
        denial = await rogue.open()
        check(denial.get("t") == "denied", "an agent with no valid token is refused",
              (denial.get("why") or ""))
        await rogue.close()

        # --- a real agent enters, labeled ---
        ghost = Client("Narusya", kind="agent", token=TOKEN)
        await ghost.open()
        gspawn = await b.wait_for(lambda f: f.get("t") == "spawn"
                                 and (f.get("who") or {}).get("kind") == "agent")
        check(gspawn is not None, "an agent can enter with its token")
        check(((gspawn or {}).get("who") or {}).get("name") == "Narusya",
              "the agent is named in the presence list")

        await ghost.send(t="screen", id="desk-crt", title="desk", lines=["$ pytest", "147 passed"])
        scr = await b.wait_for(lambda f: f.get("t") == "screen" and "147 passed" in json.dumps(f))
        check(scr is not None, "an agent's screen reaches other clients",
              json.dumps(scr.get("lines")) if scr else "none")

        # --- a human cannot paint the screen ---
        await a.send(t="screen", id="cheat", title="x", lines=["i am not an agent"])
        await asyncio.sleep(0.5)
        cheat = await b.wait_for(lambda f: f.get("t") == "screen" and f.get("id") == "cheat", timeout=0.6)
        check(cheat is None, "a human cannot paint an agent screen")

        # --- leaving ---
        await a.close()
        left = await b.wait_for(lambda f: f.get("t") == "leave", timeout=5)
        check(left is not None, "leaving is announced to the room")

        await b.close()
        await ghost.close()

        # --- the part that makes it a guest book rather than a chat log: it survives ---
        # Everything is disconnected by now, so restarting the room costs nothing and
        # answers the only question that matters about a book you sign: is it still there.
        stop_server(proc)
        proc = spawn_server()
        await wait_for_server()
        async with httpx.AsyncClient() as c:
            gb = (await c.get(BASE + "/guestbook", params={"n": 10, "verify": 1}, timeout=5)).json()
        texts = [n.get("text", "") for n in (gb.get("notes") or [])]
        check(any("was here" in t for t in texts),
              "the guest book is still there after the room restarts", str(texts)[:120])
        check(gb.get("chain_ok") is True,
              "and the chain across the restart still verifies", f"{gb.get('count')} notes")
        check(len(gb.get("notes") or []) == gb.get("count"),
              "the endpoint and the count agree about how many lines there are",
              f"{len(gb.get('notes') or [])} vs {gb.get('count')}")

        passed = sum(1 for ok, _, _ in results if ok)
        total = len(results)
        print(f"\n{passed}/{total} checks passed")
        return 0 if passed == total else 1

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
