"""A limited CurseForge key (like a CurseForge for Studios one): it may look up a mod by its ID, but CurseForge refuses
it search, game info and batch lookups (HTTP 403). Tamer must keep using it for mod names and update checks (one mod
at a time), send only search through the free proxy, not call the key rejected, and say so on Test key. A truly bad
key is still rejected."""
import json, os, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
sys.path.insert(0, sys.argv[1])

LIMITED = "$2a$10$" + "L" * 53
BAD = "$2a$10$" + "B" * 53
seen = []


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _go(self):
        k = self.headers.get("x-api-key")
        path = self.path.split("?")[0]
        seen.append((self.command, path, k))
        one = self.command == "GET" and path.startswith("/mods/") and path[6:].isdigit()
        if k == BAD or (k == LIMITED and not one):
            self.send_response(403); self.end_headers(); return
        if path.startswith("/mods/search"):
            body = {"data": [{"id": 1, "name": "Dino Storage", "authors": [{"name": "x"}], "downloadCount": 5,
                              "dateModified": "2026-10-01T00:00:00Z"}], "pagination": {"totalCount": 1}}
        elif one:
            mid = int(path[6:])
            body = {"data": {"id": mid, "name": f"Mod {mid}", "authors": [{"name": "x"}], "downloadCount": 1,
                             "dateModified": "2026-11-01T00:00:00Z"}}
        elif path == "/mods":
            n = int(self.headers.get("Content-Length") or 0)
            ids = json.loads(self.rfile.read(n) or b"{}").get("modIds", [])
            body = {"data": [{"id": i, "name": f"Mod {i}", "authors": [{"name": "x"}]} for i in ids]}
        else:
            body = {"data": {"name": "ARK: Survival Ascended"}}
        b = json.dumps(body).encode(); self.send_response(200)
        self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
    do_GET = do_POST = _go


srv = HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
os.environ["ASM_CF_BASE"] = f"http://127.0.0.1:{srv.server_port}"
import tamer as am

key = {"v": LIMITED}
cf = am.CurseForge(lambda: key["v"])

# Test key: works for lookups, can't search
ok, msg = cf.test_key(LIMITED)
assert ok and "mod names and mod update checks" in msg and "free proxy" in msg, msg
print("test key:", msg.splitlines()[0])

# mod names / update checks: still with the key, one at a time; not called rejected
seen.clear()
mods = cf.get_mods([928988, 931874, 877752])
assert sorted(m["name"] for m in mods) == ["Mod 877752", "Mod 928988", "Mod 931874"], mods
singles = [s for s in seen if s[0] == "GET" and s[1].startswith("/mods/")]
assert singles and all(s[2] == LIMITED for s in singles), seen
assert cf.key_problem == "" and not cf.using_proxy()
# the next check doesn't ask for a batch again
seen.clear(); cf.get_mods([928988])
assert [s[0] for s in seen] == ["GET"] and seen[0][2] == LIMITED, seen

# search: through the free proxy, no "rejected" warning
seen.clear()
found, total = cf.search("dino")
assert found and found[0]["name"] == "Dino Storage"
assert seen[-1][1] == "/mods/search" and seen[-1][2] is None, seen
assert cf.key_problem == "" and cf.search_limited()
seen.clear(); cf.search("rex")
assert len(seen) == 1 and seen[0][2] is None, "known limit: straight to the proxy"
print("limited key: lookups with the key, search via proxy, no rejected warning")

# a fresh session finds the limit on its own, without Test key
cf2 = am.CurseForge(lambda: LIMITED)
seen.clear()
found, _ = cf2.search("dino")
assert found and cf2.search_limited() and cf2.key_problem == ""
assert [s[2] for s in seen] == [LIMITED, LIMITED, None], seen  # search refused, lookup allowed, proxy search

# a truly bad key is still rejected, and Test key says so
cf3 = am.CurseForge(lambda: BAD)
found, _ = cf3.search("dino")
assert found and "rejected your API key" in cf3.key_problem and not cf3.search_limited()
ok, msg = cf3.test_key(BAD)
assert not ok and "rejected" in msg, msg
print("bad key still rejected")
srv.shutdown()
print("ALL OK")
