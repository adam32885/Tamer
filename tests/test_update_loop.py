"""No endless update restarts: an older number from the build lookup isn't an update; a stuck Steam update (state 0x6)
is repaired by rebuilding Steam's record; and a build that still can't be installed isn't retried every check.
A pretend SteamCMD (a Python script) fails or works depending on the scene."""
import os, sys, tempfile
sys.path.insert(0, sys.argv[1]); import tamer as am

assert am.build_newer("27817903", "27643206") and not am.build_newer("27643206", "27817903")
assert not am.build_newer("5", "5") and not am.build_newer(None, "5") and not am.build_newer("5", None)
assert am.build_newer("100", "99"), "compare as numbers, not text"

work = tempfile.mkdtemp(prefix="tamer_loop_")
scene = os.path.join(work, "scene.txt")
fake = os.path.join(work, "fake_steamcmd.py")
with open(fake, "w", encoding="utf-8") as f:
    f.write(f"""import os, sys
folder, scene = sys.argv[1], open({scene!r}).read()
acf = os.path.join(folder, "steamapps", "appmanifest_{am.ASA_APP_ID}.acf")
open({scene!r} + ".calls", "a").write(("validate" if "validate" in sys.argv else "update") + "\\n")
def write(b): open(acf, "w").write('"buildid" "%s"' % b)
if scene == "works" or (scene == "stuck record" and not os.path.exists(acf)):
    write(200); print("Success! App '{am.ASA_APP_ID}' fully installed."); sys.exit(0)
if scene == "broken" and not os.path.exists(acf): write(999)   # a half-made record must not be kept
if scene == "no network": print("FAILED (No Connection)"); sys.exit(5)
print("Error! App '{am.ASA_APP_ID}' state is " + ("0x202" if scene == "disk full" else "0x6") + " after update job."); sys.exit(8)
""")

cfg = am.AppConfig(os.path.join(work, "c.json")); cfg.data.update(backup_before_update=False)
cfg.data["servers"] = []
s = am.default_server(1, []); s.update(install_dir=os.path.join(work, "srv"), auto_update_restart=True)
cfg.servers.append(s)
exe = os.path.join(s["install_dir"], am.SERVER_EXE_REL); os.makedirs(os.path.dirname(exe)); open(exe, "w").close()
acf = os.path.join(s["install_dir"], "steamapps", f"appmanifest_{am.ASA_APP_ID}.acf"); os.makedirs(os.path.dirname(acf))

m = am.Manager(cfg, lambda *a: None); rt = m.runtime(s["id"])
real_run = am.Manager._run_streamed
am.Manager._run_streamed = lambda self, srv, cmd, on_progress=None: real_run(
    self, srv, [sys.executable, fake, srv["install_dir"]] + cmd[1:], on_progress)
m.ensure_steamcmd = lambda srv: "steamcmd"
am.time.sleep, real_sleep = (lambda n: None), am.time.sleep   # no 3 s waits between tries
alerts, started = [], []
m.alert = lambda srv, ev, title, desc="", color="info": alerts.append(title)
m._start = lambda srv: started.append(1)
m._stop = lambda srv, **k: None


def setup(name, build="100"):
    open(scene, "w").write(name); open(scene + ".calls", "w").close()
    open(acf, "w").write(f'"buildid" "{build}"')
    alerts.clear(); started.clear(); rt.log.clear(); rt.tried_build = None
    m.latest_build = "200"


def calls(): return open(scene + ".calls").read().split()
def aside(): return [f for f in os.listdir(os.path.dirname(acf)) if f.endswith(".tamer-old")]


# the record is damaged: three normal tries, then the repair gets there
setup("stuck record"); m._update(s)
assert calls() == ["update"] * 3 + ["validate"], calls()
assert m.read_installed_build(s) == "200" and rt.installed_build == "200" and not aside()
assert rt.tried_build is None and "The repair worked." in "\n".join(rt.log) and rt.progress is None

# the repair fails as well: old record back, no "files ready", and the server still starts on the old build
setup("broken"); m.op_restart(s, True)
log = "\n".join(rt.log)
assert m.read_installed_build(s) == "100" and not aside(), "the old record must come back"
assert started and "Game update failed - starting current version" in alerts
assert "Server files ready" not in log and "state 0x6" in log and "won't restart the server for build 200 again" in log
assert rt.tried_build == "200"

# an update at start that fails doesn't keep the server down
setup("broken"); s["update_on_start"] = True; m.op_start(s); s["update_on_start"] = False
assert started and "Game update failed - starting current version" in alerts

# no connection or a full disk: nothing to repair, so Steam's record isn't touched
for name in ("no network", "disk full"):
    setup(name)
    try:
        m._update(s); raise SystemExit("must fail")
    except RuntimeError as e:
        assert ("disk looks full" in str(e)) == (name == "disk full"), e
    assert calls() == ["update"] * 3 and m.read_installed_build(s) == "100"

# the automatic check: one restart per build, none for an older number
ops = []
m.is_running = lambda srv: True
m.run_op = lambda srv, label, fn, *a: ops.append(label)   # returns None = not started, which clears the target
def check(latest):
    ops.clear(); m.fetch_latest_build = lambda: latest; m.check_updates(); return len(ops)
setup("broken")
assert check("200") == 1, "a newer build restarts"
m.is_running = lambda srv: False
m.op_restart(s, True)
m.is_running = lambda srv: True
assert check("200") == 0 and check("200") == 0, "the same build must not be tried again"
assert check("300") == 1, "a newer build is tried"
setup("works", build="250")
assert check("200") == 0 and not m.update_available(s), "the lookup is behind Steam: not an update"
assert not any("update released" in a for a in alerts)

# Update all skips a server that's ahead of the lookup, and says which build it has
m.is_running = lambda srv: False
m.fetch_latest_build = lambda: "200"
assert m.update_all([s], warn=False)[s["id"]] == "Up to date (build 250)" and calls() == []
am.time.sleep = real_sleep
print("update loops: older number ignored, stuck record repaired or put back, failed build tried once, "
      "no repair without a Steam state, Update all skips")
