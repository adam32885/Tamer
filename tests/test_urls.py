"""CurseForge addresses: with no key Tamer uses the free proxy's current address (api.curse.tools/v1) and falls back
to its old one (/v1/cf), remembering whichever answered; with a key it goes to CurseForge itself."""
import io, json, sys, os; sys.path.insert(0, sys.argv[1]); os.environ.pop("ASM_CF_BASE", None)
import tamer as am
urls = []
def fake(req, timeout=0):
    urls.append((req.full_url, req.get_header("X-api-key"))); raise am.urllib.error.HTTPError(req.full_url, 404, "nf", {}, None)
am.urllib.request.urlopen = fake
for key in ("", "MYKEY"):
    try: am.CurseForge(lambda k=key: k).search("dino")
    except RuntimeError as e: print(e, "\n")
for u in urls: print(u)
assert urls[0][0].startswith("https://api.curse.tools/v1/mods/search?") and urls[0][1] is None
assert urls[1][0].startswith("https://api.curse.tools/v1/cf/mods/search?") and urls[1][1] is None, "old address as backup"
assert urls[2][0].startswith("https://api.curseforge.com/v1/mods/search?") and urls[2][1] == "MYKEY"
assert len(urls) == 3, "a key never falls back to the proxy addresses on a 404"


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


# the new address fails, the old one answers: it's used, and remembered for the next request
urls.clear()
def old_only(req, timeout=0):
    urls.append(req.full_url)
    if "/v1/cf/" not in req.full_url:
        raise am.urllib.error.HTTPError(req.full_url, 404, "nf", {}, None)
    return Resp(json.dumps({"data": [], "pagination": {"totalCount": 0}}).encode())
am.urllib.request.urlopen = old_only
cf = am.CurseForge(lambda: "")
cf.search("dino"); cf.search("rex")
assert [("/v1/cf/" in u) for u in urls] == [False, True, True], urls

# other errors (e.g. 403 refused) don't hop between addresses
urls.clear()
def refused(req, timeout=0):
    urls.append(req.full_url); raise am.urllib.error.HTTPError(req.full_url, 403, "no", {}, None)
am.urllib.request.urlopen = refused
try:
    am.CurseForge(lambda: "").search("dino")
except RuntimeError as e:
    assert "refused" in str(e), e
assert len(urls) == 1, urls
print("urls ok")
