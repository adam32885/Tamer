"""Settings ARK added in 2026: the Game tab's "Newer ARK settings" group writes them to the right file and section,
blank ones aren't written, the Hexagon store tick box reaches the launch command, and Troubleshoot says when the
Club ARK map is missing its mod (or has it as a passive mod)."""
import os, sys, traceback
sys.path.insert(0, sys.argv[1]); import tamer as am; import tkinter as tk

cfg = am.AppConfig(); s0 = cfg.servers[0]; s0["cluster"] = False; cfg.save()
am.messagebox.askyesno = lambda *a, **k: True
for f in ("showinfo", "showerror", "showwarning"):
    setattr(am.messagebox, f, lambda *a, **k: None)
root = tk.Tk(); app = am.App(root); errors = []
root.report_callback_exception = lambda *a: (errors.append(a), traceback.print_exception(*a))

SET = {(am.GUS, am.SS, "ElementalIslandShutdownFrequencyMultiplier"): "0",
       (am.GUS, am.SS, "AllowVariantDinoPacks"): "True",
       (am.GINI, am.GM, "LimitReplicatorsPerSaddle"): "-1",
       (am.GINI, am.GM, "NumGachasPerTribeForPenalty"): "50"}


def club(mods, passive=""):
    s = dict(app.current(), map="BobsMissions_WP", mods=mods, passive_mods=passive)
    app.mgr.is_installed = lambda s: True  # Troubleshoot stops early when there's no server to look at
    try:
        return [f for f in am.diagnose_server(app.mgr, s) if "Club ARK" in f["title"]]
    finally:
        del app.mgr.is_installed


def body():
    group = dict(am.COMMON_SETTINGS)["Newer ARK settings"]
    keys = [x[:3] for _g, items in am.COMMON_SETTINGS for x in items]
    assert len(keys) == len(set(keys)), "a setting is listed twice"
    for k, v in SET.items():
        app.common_vars[k].set(v)
    app.ini_nb.select(0); root.update()
    app._save_ini()
    s = app.current()
    text = {f: am.read_text_file(app._ini_path(s, f)) for f in (am.GUS, am.GINI)}
    for (f, sec, key), v in SET.items():
        assert am.ini_get(text[f], sec, key) == v, (key, text[f])
    for f, sec, key, *_ in group:
        if (f, sec, key) not in SET:
            assert key not in text[am.GUS] + text[am.GINI], f"blank {key} was written"
    app.cmd_vars["-DisableHexagonStore"].set(True)
    assert app._save_form() is True
    assert "-DisableHexagonStore" in app.mgr.build_command(app.current())
    assert club("") and club("1005639", passive="1005639") and not club("1005639")


def a():
    try:
        body()
    except Exception as e:
        traceback.print_exc(); errors.append(e)
    finally:
        app.mgr.stop_event.set(); root.destroy()


root.after(1500, a); root.mainloop()
assert not errors, errors
print("GUI OK")
