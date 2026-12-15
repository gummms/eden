"""The desktop window. Counts and reads only through the shared word rule and reader (D001)."""
import ctypes
import os
import tkinter as tk
from types import SimpleNamespace
from tkinter import filedialog
from tkinter import font as tkfont

from . import count_words, read_text

# Copy, from design.md section 3. Plain data and functions: testable without Tk.
NO_FILE = "No file chosen"
IDLE = "Open a file or paste text, then count."
PASTED = "in pasted text"
FILETYPES = [("Text files (*.txt)", "*.txt"), ("All files (*.*)", "*.*")]

COLOURS = dict(bg="#FFFFFF", text="#1F2328", muted="#57606A", border="#6E7781", accent="#0B5CAD",
               on_accent="#FFFFFF", error="#B42318")
HIGH_CONTRAST = dict(bg="SystemWindow", text="SystemWindowText", muted="SystemWindowText",
                     border="SystemWindowText", accent="SystemHighlight", on_accent="SystemHighlightText",
                     error="SystemWindowText")

P1, P2, P3 = "6p", "12p", "18p"  # space-1, space-2, space-3
DIP1, DIP2 = "0.75p", "1.5p"  # 1 and 2 DIP (docs/ARCHITECTURE.md, GUI toolkit mapping)


def count_line(n):
    return f"{n} word" if n == 1 else f"{n} words"


def source_line(name):
    return f"in {name}"


def error_lines(name):
    return (f'Can\'t read "{name}".',
            "The file may be missing, locked, or not open to your account. Choose another file.")


def middle_cut(name, room, measure):
    """Shorten name with an ellipsis in the middle until measure(result) <= room."""
    if measure(name) <= room:
        return name
    for keep in range(len(name) - 1, 0, -1):  # characters kept; the head gets the odd one
        cut = name[:(keep + 1) // 2] + "…" + name[len(name) - keep // 2:]
        if measure(cut) <= room:
            return cut
    return "…"


def high_contrast_on():
    class HighContrast(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwFlags", ctypes.c_uint), ("scheme", ctypes.c_wchar_p)]

    hc = HighContrast(ctypes.sizeof(HighContrast), 0, None)
    try:
        ctypes.windll.user32.SystemParametersInfoW(0x42, hc.cbSize, ctypes.byref(hc), 0)  # SPI_GETHIGHCONTRAST
    except Exception:  # not Windows: no high contrast to follow
        return False
    return bool(hc.dwFlags & 1)  # HCF_HIGHCONTRASTON


def dpi_aware():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # system DPI aware
    except Exception:  # not Windows, or the process is already aware
        pass


class App:
    def __init__(self, root, colours=None):
        self.root = root
        c = self.c = SimpleNamespace(**(colours or (HIGH_CONTRAST if high_contrast_on() else COLOURS)))
        self.file_name, self.file_path, self.tip = NO_FILE, None, None
        self.ask_path = filedialog.askopenfilename  # a test swaps it for a function that returns a path
        px = root.winfo_fpixels("1p")

        def font(pt, family="Segoe UI"):
            return tkfont.Font(root, family=family, size=-round(pt * px))

        self.body, self.small, self.count = font(12), font(10.5), font(18, "Segoe UI Semibold")

        root.title("Word Count")
        root.configure(bg=c.bg)
        root.geometry(f"{round(root.winfo_fpixels('420p'))}x{round(root.winfo_fpixels('315p'))}")
        root.minsize(round(root.winfo_fpixels("270p")), round(root.winfo_fpixels("294p")))

        body = tk.Frame(root, bg=c.bg)
        body.pack(fill="both", expand=True, padx=P3, pady=P3)
        body.columnconfigure(0, weight=1)
        body.rowconfigure(2, weight=1, minsize="66p")  # row C: the only row that grows; 54p box + the 12p gap below
        body.rowconfigure(4, minsize="54p")  # row E: fixed minimum so the layout never jumps

        row_a = tk.Frame(body, bg=c.bg)
        row_a.grid(row=0, sticky="ew", pady=(0, P2))
        row_a.columnconfigure(1, weight=1)
        self.open_button = self._button(row_a, "Open file…", self.on_open, primary=False)
        self.open_button.master.grid(row=0, column=0)
        self.file_label = tk.Label(row_a, text=NO_FILE, anchor="w", width=1, padx=0, pady=0, bd=0, font=self.small,
                                   fg=c.muted, bg=c.bg)
        self.file_label.grid(row=0, column=1, sticky="ew", padx=(P1, 0))
        self.file_label.bind("<Configure>", self._fit_label)
        self.file_label.bind("<Enter>", self.show_tip)
        self.file_label.bind("<Leave>", self.hide_tip)

        tk.Label(body, text="Or paste text", anchor="w", padx=0, pady=0, bd=0, font=self.small, fg=c.text, bg=c.bg).grid(
            row=1, sticky="ew", pady=(0, P2))

        frame = tk.Frame(body, bg=c.border)  # the 1 DIP border
        frame.grid(row=2, sticky="nsew", pady=(0, P2))
        inner = tk.Frame(frame, bg=c.bg)
        inner.pack(fill="both", expand=True, padx=DIP1, pady=DIP1)
        inner.columnconfigure(0, weight=1)
        inner.rowconfigure(0, weight=1)
        self.text = tk.Text(inner, wrap="word", height=1, width=1, font=self.body, fg=c.text, bg=c.bg,
                            insertbackground=c.text, bd=0, highlightthickness=0, padx=P1, pady=P1, takefocus=1)
        self.text.grid(row=0, column=0, sticky="nsew")
        self.scroll = tk.Scrollbar(inner, command=self.text.yview, takefocus=0)
        self.text.configure(yscrollcommand=self._scroll_set)

        self.count_button = self._button(body, "Count text", self.on_count, primary=True)
        self.count_button.master.grid(row=3, sticky="e", pady=(0, P2))

        row_e = tk.Frame(body, bg=c.bg)
        row_e.grid(row=4, sticky="new")
        self.line1 = tk.Label(row_e, anchor="w", justify="left", padx=0, pady=0, bd=0, bg=c.bg)
        self.line2 = tk.Label(row_e, anchor="w", justify="left", padx=0, pady=0, bd=0, bg=c.bg)
        self.line1.pack(fill="x")
        self.line2.pack(fill="x")
        row_e.bind("<Configure>", lambda e: [w.configure(wraplength=e.width) for w in (self.line1, self.line2)])
        self._idle()

        self.text.bind("<<Modified>>", self._modified)
        self.text.bind("<Tab>", self._next)
        self.text.bind("<Shift-Tab>", self._prev)
        for key in ("<Control-Return>", "<Control-o>", "<Control-O>"):  # beat the Text class bindings
            self.text.bind(key, self.on_count if key == "<Control-Return>" else self.on_open)
        root.bind_all("<Control-Return>", self.on_count)
        root.bind_all("<Control-o>", self.on_open)
        root.bind_all("<Control-O>", self.on_open)

    def _button(self, parent, label, command, primary):
        c = self.c
        fill, ink = (c.accent, c.on_accent) if primary else (c.bg, c.text)
        edge = 0 if primary else DIP1
        outer = tk.Frame(parent, bg=c.bg if primary else c.border)  # secondary: the 1 DIP border
        button = tk.Button(outer, text=label, command=command, font=self.body, bg=fill, fg=ink,
                           activebackground=fill, activeforeground=ink, relief="flat", bd=0, padx=P2, pady=P1,
                           highlightthickness=DIP2, highlightbackground=c.bg, highlightcolor=c.accent,
                           takefocus=1)  # the 2 DIP ring; hover and pressed keep the resting colours
        button.pack(padx=edge, pady=edge)
        return button

    def _scroll_set(self, first, last):
        if float(first) <= 0.0 and float(last) >= 1.0:
            self.scroll.grid_remove()
        else:
            self.scroll.grid(row=0, column=1, sticky="ns")
        self.scroll.set(first, last)

    def _next(self, event):  # Tab inside the text area moves focus and inserts nothing
        event.widget.tk_focusNext().focus_set()
        return "break"

    def _prev(self, event):  # <Tab> also matches Shift+Tab, so this one is bound more specifically
        event.widget.tk_focusPrev().focus_set()
        return "break"

    def _fit_label(self, event=None):
        room = self.file_label.winfo_width()
        shown = self.file_name if room <= 1 else middle_cut(self.file_name, room, self.small.measure)
        self.file_label.configure(text=shown)

    def show_tip(self, event=None):
        if not self.file_path or self.tip:
            return
        c = self.c
        self.tip = tip = tk.Toplevel(self.root)
        tip.wm_overrideredirect(True)
        tk.Label(tip, text=self.file_path, font=self.small, fg=c.text, bg=c.bg, padx=P1, pady=P1, bd=0,
                 highlightthickness=DIP1, highlightbackground=c.border).pack()
        tip.wm_geometry(f"+{self.root.winfo_pointerx() + 12}+{self.root.winfo_pointery() + 18}")

    def hide_tip(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None

    def _show(self, first, second, error=False):
        c = self.c
        self.line1.configure(text=first, font=self.body if error else self.count, fg=c.error if error else c.text)
        self.line2.configure(text=second, font=self.small, fg=c.error if error else c.muted)

    def _idle(self):
        self.line1.configure(text=IDLE, font=self.small, fg=self.c.muted)
        self.line2.configure(text="")

    def rows(self):
        """The two texts of row E, as shown."""
        return self.line1.cget("text"), self.line2.cget("text")

    def _modified(self, event=None):
        if self.text.edit_modified():
            self.text.edit_modified(False)
            self._idle()

    def _restore(self, widget):
        if widget is not None:
            try:
                widget.focus_set()
            except tk.TclError:  # the widget is gone
                pass

    def open_path(self, path):
        """The file handler: what the picker does with a chosen path."""
        self.file_name, self.file_path = os.path.basename(path), os.path.normpath(path)
        self._fit_label()
        try:
            n = count_words(read_text(path))
        except (OSError, ValueError):  # missing, locked, no permission, a folder, not text
            self._show(*error_lines(self.file_name), error=True)
        else:
            self._show(count_line(n), source_line(self.file_name))

    def on_open(self, event=None):
        before = self.root.focus_get()
        path = self.ask_path(parent=self.root, title="Open a text file", filetypes=FILETYPES)
        if path:  # cancel gives "" and changes nothing
            self.open_path(path)
        self._restore(before)
        return "break"

    def on_count(self, event=None):
        before = self.root.focus_get()
        contents = self.text.get("1.0", "end-1c")
        self.text.edit_modified(False)  # a queued <<Modified>> from earlier typing must not undo this result
        self._show(count_line(count_words(contents)), PASTED)
        self._restore(before)
        return "break"


def run():
    dpi_aware()  # before Tk starts
    root = tk.Tk()
    App(root)
    root.mainloop()
