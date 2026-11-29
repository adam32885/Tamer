"""Launch tab 'Delete the mods folder on next start': ticking saves straight away (no Save button needed), switching
servers shows each one's own setting, and when a start uses it the tick box turns itself off on screen."""
import os, sys, time
sys.path.insert(0, sys.argv[1]); import tamer as am; import tkinter as tk
cfg = am.AppConfig()
while len(cfg.servers) < 2: cfg.servers.append(am.default_server(len(cfg.servers) + 1, cfg.servers))
cfg.save()
root = tk.Tk(); app = am.App(root); errors = []; root.report_callback_exception = lambda *a: errors.append(a)


def settle(secs=0.6):
    end = time.time() + secs
    while time.time() < end:
        root.update(); time.sleep(0.03)


def select(s):
    app.tree.selection_set(s["id"]); app._on_select(); settle()


def a():
    try:
        b()
    except Exception:
        import traceback; traceback.print_exc(); errors.append("failed")
    app.mgr.stop_event.set(); root.destroy()


def b():
    s1, s2 = app.cfg.servers[:2]
    select(s1)
    assert app.cmd_clean_mods.get() is False
    app.cmd_clean_mods.set(True); app._set_clean_mods()
    assert s1["clean_mods_next_start"] is True and am.AppConfig().servers[0]["clean_mods_next_start"] is True
    select(s2)
    assert app.cmd_clean_mods.get() is False, "each server has its own setting"
    select(s1)
    assert app.cmd_clean_mods.get() is True
    # a start uses it (folder not there) and the box clears itself
    app.mgr._clean_mods_folder(s1); settle()
    assert s1["clean_mods_next_start"] is False and app.cmd_clean_mods.get() is False
    print("launch tab tick box: saves at once, per server, clears itself after the start")


root.after(1500, a); root.mainloop(); print("errors:", errors); assert not errors; print("GUI OK")
