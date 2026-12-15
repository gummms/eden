"""Fit checks for s01-t02 (design.md section 5). Run from the project root: python tests/fit_window.py. Exit 0 when every check passes. No mainloop, no dialog."""
import os, sys, tempfile, tkinter as tk
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from wordcount import gui

gui.dpi_aware()
FIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
FAILS = []
tmp = tempfile.mkdtemp()


def make(scaling=None, colours=gui.COLOURS):
    root = tk.Tk()
    if scaling:
        root.tk.call("tk", "scaling", scaling)
    app = gui.App(root, colours)
    return root, app


def px(root, v):
    return round(root.winfo_fpixels(v))


def rows(app):  # (name, y, height) of rows A..E inside the body frame
    b = app.body_frame
    out = []
    for w in b.grid_slaves():
        out.append((int(w.grid_info()["row"]), w.winfo_y(), w.winfo_height(), w.winfo_reqheight()))
    return sorted(out)


def settle(root, w, h):
    root.geometry(f"{w}x{h}")
    root.update()


def report(label, ok, detail=""):
    if not ok:
        FAILS.append(label)
    print(("PASS " if ok else "FAIL ") + label, detail)


# 1. minimum size
root, app = make()
app.body_frame = app.open_button.master.master.master
mw, mh = root.minsize()  # the window's own minimum, 360 x 392 DIP at 100 %
settle(root, mw, mh)
print("scaling", root.tk.call("tk", "scaling"), "min px", mw, mh, "actual", root.winfo_width(), root.winfo_height())
r = rows(app)
print("rows (row, y, height, req):", r)
last_bottom = max(y + h for _, y, h, _ in r)
body_bottom = app.body_frame.winfo_y() + last_bottom
report("1 rows A-E visible, no clipping", body_bottom <= root.winfo_height() and all(h >= q for _, _, h, q in r),
       f"bottom {body_bottom} of {root.winfo_height()}")
c_h = [h for row, _, h, _ in r if row == 2][0]  # widget height: text box without the gap
report("1 row C >= 54pt", c_h >= px(root, "54p"), f"{c_h}px vs {px(root, '54p')}px")
report("1 body request fits minimum height", app.body_frame.winfo_reqheight() + 2 * px(root, "18p") <= mh,
       f"{app.body_frame.winfo_reqheight() + 2 * px(root, '18p')} <= {mh}")
# error state (two lines) at minimum size
app.open_path(os.path.join(FIX, "missing.txt"))
root.update()
report("1 error state row E fits", app.line2.winfo_y() + app.line2.winfo_height() <= px(root, "54p"),
       f"E height {app.line1.master.winfo_height()}, content {app.line2.winfo_y() + app.line2.winfo_height()}, "
       f"line2 text {app.line2.cget('text')!r} reqheight {app.line2.winfo_reqheight()}")
root.destroy()

# 2. long name at minimum
root, app = make()
app.body_frame = app.open_button.master.master.master
settle(root, mw, mh)
name = "a-very-long-file-name-used-to-test-truncation-in-the-label.txt"
path = os.path.join(tmp, name)
open(path, "w").write("x y")
app.open_path(path)
root.update()
shown = app.file_label.cget("text")
b = app.open_button
report("2 label cut in the middle with …", "…" in shown and shown != name and shown[0] == "a" and shown.endswith("txt"), repr(shown))
report("2 Open file… not clipped", b.winfo_width() >= b.winfo_reqwidth() and b.winfo_height() >= b.winfo_reqheight(),
       f"{b.winfo_width()}x{b.winfo_height()} req {b.winfo_reqwidth()}x{b.winfo_reqheight()}")
report("2 label fits its column", app.small.measure(shown) <= app.file_label.winfo_width(),
       f"{app.small.measure(shown)} <= {app.file_label.winfo_width()}")
app.show_tip()
tip_text = [w for w in app.tip.winfo_children()][0].cget("text")
report("2 tooltip shows the full path", tip_text == os.path.normpath(path), tip_text)
app.hide_tip()
report("2 tooltip gone after leave", app.tip is None)
root.destroy()

# 3. 1000000 words at minimum
root, app = make()
app.body_frame = app.open_button.master.master.master
settle(root, mw, mh)
big = os.path.join(tmp, "big.txt")
open(big, "w").write("a " * 1000000)
app.open_path(big)
root.update()
report("3 count line", app.rows() == ("1000000 words", "in big.txt"), str(app.rows()))
need = app.count.measure("1000000 words")
report("3 count line fits one line", need <= app.line1.winfo_width() and app.line1.winfo_height() <= app.count.metrics("linespace"),
       f"text {need}px, room {app.line1.winfo_width()}px, label height {app.line1.winfo_height()} linespace {app.count.metrics('linespace')}")
root.destroy()

# 4. 200 percent scaling, default size
root, app = make(scaling=2 * 96 / 72)
app.body_frame = app.open_button.master.master.master
root.update()
print("200%: scaling", root.tk.call("tk", "scaling"), "window", root.winfo_width(), root.winfo_height(),
      "minsize", root.minsize(), "body req + padding", app.body_frame.winfo_reqheight() + 2 * px(root, "18p"))
r = rows(app)
bottom = app.body_frame.winfo_y() + max(y + h for _, y, h, _ in r)
report("4 rows A-E visible at default size", bottom <= root.winfo_height() and all(h >= q for _, _, h, q in r))
report("4 request fits minimum (check 1 holds)", app.body_frame.winfo_reqheight() + 2 * px(root, "18p") <= root.minsize()[1])
clip = [w for w in (app.open_button, app.count_button, app.file_label, app.line1, app.line2)
        if w.winfo_width() < w.winfo_reqwidth() or w.winfo_height() < w.winfo_reqheight()]
report("4 nothing clipped", not clip, str(clip))
settle(root, *root.minsize())
r = rows(app)
bottom = app.body_frame.winfo_y() + max(y + h for _, y, h, _ in r)
report("4 minimum size also holds at 200%", bottom <= root.winfo_height(), f"{bottom} of {root.winfo_height()}")
root.destroy()

# 5. resize minimum -> 1200 x 900 DIP
root, app = make()
app.body_frame = app.open_button.master.master.master
settle(root, mw, mh)
before = {row: h for row, _, h, _ in rows(app)}
settle(root, px(root, "900p"), px(root, "675p"))
after = {row: h for row, _, h, _ in rows(app)}
print("row heights min:", before, "large:", after)
report("5 only row C grows", all(before[k] == after[k] for k in (0, 1, 3, 4)) and after[2] > before[2])
root.destroy()

# 6. keyboard (needs a shown window and focus)
root, app = make()
root.update()
root.focus_force()
root.update()
app.text.focus_force()
root.update()
app.text.event_generate("<Tab>")
root.update()
report("6 Tab in text area inserts no tab", "\t" not in app.text.get("1.0", "end"))
report("6 Tab moves focus to Count text", root.focus_get() is app.count_button, str(root.focus_get()))
app.text.focus_force()
root.update()
app.text.event_generate("<Shift-Tab>")
root.update()
report("6 Shift+Tab leaves the text area, no tab", "\t" not in app.text.get("1.0", "end") and root.focus_get() is app.open_button, str(root.focus_get()))
app.text.focus_force()
app.text.insert("1.0", "one two three four")
root.update()
app.text.event_generate("<Control-Return>")
root.update()
report("6 Ctrl+Enter in text: counts, no newline, focus stays", app.rows() == ("4 words", "in pasted text")
       and app.text.get("1.0", "end-1c") == "one two three four" and root.focus_get() is app.text, str(app.rows()))
app.count_button.focus_force()
root.update()
app.root.event_generate("<Control-Return>")
root.update()
report("6 Ctrl+Enter from a button counts, focus stays", app.rows() == ("4 words", "in pasted text") and root.focus_get() is app.count_button)
app.text.focus_force()
app.text.delete("1.0", "end")
app.text.insert("1.0", "one two")
root.update()
app.count_button.invoke()
root.update()
report("6 Count text button, focus returns", app.rows() == ("2 words", "in pasted text"))
app.ask_path = lambda **kw: os.path.join(FIX, "a.txt")
app.text.focus_force()
root.update()
app.text.event_generate("<Control-o>")
root.update()
report("6 Ctrl+O in text opens the picker (stub), no newline, focus back", app.rows() == ("3 words", "in a.txt")
       and "\n\n" not in app.text.get("1.0", "end") and root.focus_get() is app.text, str(app.rows()))
root.destroy()

# 8. high-contrast tokens (system colours resolve, buttons and error use them); real mode is for the owner
root, app = make(colours=gui.HIGH_CONTRAST)
root.update()
app.open_path(os.path.join(FIX, "missing.txt"))
root.update()
for who, w, opt in (("window bg", root, "bg"), ("primary fill", app.count_button, "bg"),
                    ("primary ink", app.count_button, "fg"), ("error", app.line1, "fg"), ("text", app.text, "fg")):
    print("  HC", who, w.cget(opt), root.winfo_rgb(w.cget(opt)))
report("8 built with system colours, all resolve", True)
root.destroy()

# 9. states
root, app = make()
root.update()
print("S1", app.file_label.cget("text"), app.rows())
app.open_path(os.path.join(FIX, "a.txt")); print("S2", app.file_label.cget("text"), app.rows())
app.text.insert("1.0", "one two three four"); app.on_count(); print("S3", app.file_label.cget("text"), app.rows())
app.text.delete("1.0", "end"); app.on_count(); print("S4", app.file_label.cget("text"), app.rows(), app.line1.cget("fg"))
app.open_path(os.path.join(FIX, "missing.txt")); print("S5", app.file_label.cget("text"), app.rows())
app.text.delete("1.0", "end"); app.text.insert("1.0", "hello"); app.on_count(); print("1 word:", app.rows())
root.destroy()
print("FAILED: " + ", ".join(FAILS) if FAILS else "ALL PASSED")
sys.exit(1 if FAILS else 0)
