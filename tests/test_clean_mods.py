"""'Delete the mods folder on next start' (Launch tab): the start deletes the install's Mods folder once and turns the
setting off; it does nothing while another server running from the same install folder uses those mods; a folder that
can't be deleted keeps the setting on; and it isn't copied to other servers."""
import os, sys, tempfile
sys.path.insert(0, sys.argv[1]); import tamer as am

work = tempfile.mkdtemp(prefix="tamer_clean_mods_")
cfg = am.AppConfig(os.path.join(work, "config.json"))
a = am.default_server(1, []); b = am.default_server(2, [a])
a["install_dir"] = b["install_dir"] = os.path.join(work, "install")  # two maps sharing one install
cfg.data["servers"] = [a, b]
mgr = am.Manager(cfg, lambda *k, **kw: None)
running = set()
mgr.is_running = lambda s: s["id"] in running
log = lambda s: "\n".join(mgr.runtime(s["id"]).log)
mods = os.path.join(a["install_dir"], am.MODS_REL)
saves = os.path.join(a["install_dir"], am.SAVED_REL)


def make_mods():
    os.makedirs(os.path.join(mods, "83374", "928988"), exist_ok=True)
    open(os.path.join(mods, "83374", "928988", "mod.pak"), "w").close()
    os.makedirs(saves, exist_ok=True)
    open(os.path.join(saves, "keep.txt"), "w").close()


assert am.default_server(3, [])["clean_mods_next_start"] is False
assert "clean_mods_next_start" in am.COPY_KEEP_SETTINGS, "a one-time setting mustn't be copied to other servers"

# off: nothing happens
make_mods()
mgr._clean_mods_folder(a)
assert os.path.isdir(mods)

# the other map in the same install is running: skipped, stays on
a["clean_mods_next_start"] = True; running.add(b["id"])
mgr._clean_mods_folder(a)
assert os.path.isdir(mods) and a["clean_mods_next_start"] is True
assert f"'{b['name']}' runs from the same install folder" in log(a), log(a)

# a folder that can't be deleted: stays on, says so
running.clear()
real_rmtree = am.shutil.rmtree
am.shutil.rmtree = lambda p: (_ for _ in ()).throw(PermissionError("in use"))
mgr._clean_mods_folder(a)
am.shutil.rmtree = real_rmtree
assert a["clean_mods_next_start"] is True and "tries again at the next start" in log(a), log(a)

# deleted once, setting turned off and saved; saves untouched
mgr._clean_mods_folder(a)
assert not os.path.exists(mods) and os.path.isfile(os.path.join(saves, "keep.txt"))
assert a["clean_mods_next_start"] is False and "every mod downloads fresh" in log(a)
assert am.AppConfig(os.path.join(work, "config.json")).servers[0]["clean_mods_next_start"] is False

# no folder at all: still turns off
a["clean_mods_next_start"] = True
mgr._clean_mods_folder(a)
assert a["clean_mods_next_start"] is False and "no mods folder to delete" in log(a)

# a server start runs it (start, scheduled and crash restarts all go through _start)
class Reached(Exception):
    pass
mgr.is_installed = lambda s: True
mgr.ports_in_use_by_other = lambda s: None
mgr._clean_mods_folder = lambda s: (_ for _ in ()).throw(Reached())
try:
    mgr._start(a)
    raise AssertionError("_start didn't clean the mods folder")
except Reached:
    pass
print("clean mods: deleted once then off, skipped while the shared install runs, kept on after a failure, run by start")
