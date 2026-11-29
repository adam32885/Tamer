"""Update all window size: at every text size it opens showing all 9 servers with nothing cut off, it can be dragged
bigger (the server list grows and the top text re-wraps wider), and at its smallest size the buttons and checkboxes
still fit."""
import sys, time
sys.path.insert(0, sys.argv[1]); import tamer as am; import tkinter as tk
from tkinter import ttk
cfg = am.AppConfig(); cfg.data["theme"] = "dark"
while len(cfg.servers) < 9: cfg.servers.append(am.default_server(len(cfg.servers) + 1, cfg.servers))
cfg.save()
root = tk.Tk(); app = am.App(root); errors = []; root.report_callback_exception = lambda *a: errors.append(a)


def settle():
    for _ in range(10):
        root.update(); time.sleep(0.03)


def widgets(w, kind):
    out = [w] if isinstance(w, kind) else []
    for c in w.winfo_children():
        out += widgets(c, kind)
    return out


def inside(d, w, what):
    """w is fully visible inside window d."""
    right, bottom = d.winfo_rootx() + d.winfo_width(), d.winfo_rooty() + d.winfo_height()
    assert w.winfo_ismapped() and w.winfo_width() > 1, what
    assert w.winfo_rootx() + w.winfo_width() <= right + 1, (what, "cut off on the right")
    assert w.winfo_rooty() + w.winfo_height() <= bottom + 1, (what, "cut off at the bottom")


def check_all_fit(d, when):
    for b in widgets(d, ttk.Button) + widgets(d, ttk.Checkbutton):
        inside(d, b, f"{b.cget('text')!r} {when}")


def a():
    try:
        b()
    except Exception:
        import traceback; traceback.print_exc(); errors.append("failed")
    app.mgr.stop_event.set(); root.destroy()


def b():
    report = []
    for size in ("normal", "large", "larger"):
        app.cfg.data["text_size"] = size; am.set_text_scale(am.text_scale_of(app.cfg)); app.apply_theme(); settle()
        if getattr(app, "_update_all_win", None) is not None:
            app._update_all_win.destroy(); app._update_all_win = None
        app._update_all_dialog(); d = app._update_all_win; settle()
        tree = d.ua_tree
        assert d.resizable() == (True, True), d.resizable()
        # opens showing every server
        last = tree.get_children()[-1]
        assert len(tree.get_children()) == 9 and tree.bbox(last), f"{size}: not all servers show"
        inside(d, tree, f"server list ({size})")
        check_all_fit(d, f"when opened ({size})")
        w0, h0, tree_h0 = d.winfo_width(), d.winfo_height(), tree.winfo_height()
        intro = widgets(d, ttk.Label)[0]
        wrap0 = int(str(intro.cget("wraplength")))
        # dragged bigger: the list gets taller, the text wraps wider
        d.geometry(f"{w0 + 300}x{h0 + 200}"); settle()
        assert tree.winfo_height() > tree_h0 + 150, (size, tree_h0, tree.winfo_height())
        assert int(str(intro.cget("wraplength"))) > wrap0 + 250, (size, wrap0, intro.cget("wraplength"))
        # shrunk to the smallest it allows: everything still fits
        mw, mh = d.minsize()
        d.geometry(f"{mw}x{mh}"); settle()
        check_all_fit(d, f"at the smallest size ({size})")
        assert tree.winfo_height() > 20, f"{size}: the server list disappeared"
        report.append(f"{size}: opens {w0}x{h0}, min {mw}x{mh}")
    print("; ".join(report))


root.after(1500, a); root.mainloop(); print("errors:", errors); assert not errors; print("GUI OK")
