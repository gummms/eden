import os
import subprocess
import sys
import tkinter as tk
import unittest

from wordcount import gui

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "tests", "fixtures")


def fx(name):
    return os.path.join(FIX, name)


class CopyTest(unittest.TestCase):
    def test_count_line(self):
        self.assertEqual([gui.count_line(n) for n in (0, 1, 12345)], ["0 words", "1 word", "12345 words"])

    def test_error_lines(self):
        self.assertEqual(gui.error_lines("a.txt")[0], 'Can\'t read "a.txt".')

    def test_middle_cut(self):
        self.assertEqual(gui.middle_cut("abcdefghij", 5, len), "ab…ij")
        self.assertEqual(gui.middle_cut("abc", 5, len), "abc")


class WindowTest(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()  # never shown
        self.app = gui.App(self.root, gui.COLOURS)
        self.root.update_idletasks()
        self.addCleanup(self.root.destroy)

    def label(self):
        return self.app.file_label.cget("text")

    def test_launch_state(self):
        self.assertEqual(self.label(), "No file chosen")
        self.assertEqual(self.app.rows(), (gui.IDLE, ""))
        self.assertEqual(self.root.title(), "Word Count")

    def test_file_a(self):  # criterion 11
        self.app.open_path(fx("a.txt"))
        self.assertEqual(self.app.rows(), ("3 words", "in a.txt"))
        self.assertEqual(self.label(), "a.txt")

    def test_file_p_matches_cli(self):  # criterion 14
        self.app.open_path(fx("p.txt"))
        out = subprocess.run([sys.executable, "-m", "wordcount", os.path.join("tests", "fixtures", "p.txt")],
                             cwd=ROOT, capture_output=True, text=True).stdout
        self.assertEqual(self.app.rows()[0], f"{out.split()[0]} words")
        self.assertEqual(self.app.rows()[0], "4 words")

    def test_count_text(self):  # criterion 12
        self.app.text.insert("1.0", "one two three four")
        self.app.on_count()
        self.root.update()
        self.assertEqual(self.app.rows(), ("4 words", "in pasted text"))

    def test_count_empty(self):  # criterion 13
        self.app.on_count()
        self.assertEqual(self.app.rows(), ("0 words", "in pasted text"))
        self.assertEqual(self.app.line1.cget("fg"), gui.COLOURS["text"])

    def test_one_word(self):
        self.app.text.insert("1.0", "hello")
        self.app.on_count()
        self.assertEqual(self.app.rows()[0], "1 word")

    def test_unreadable(self):  # criterion 15
        for name in ("missing.txt", "bad.txt"):
            with self.subTest(name):
                self.app.open_path(fx(name))
                first, second = self.app.rows()
                self.assertEqual((first, second), gui.error_lines(name))
                self.assertFalse(any(ch.isdigit() for ch in first + second))
                self.assertEqual(self.app.line1.cget("fg"), gui.COLOURS["error"])
                self.assertEqual(self.label(), name)
                self.assertTrue(self.root.winfo_exists())

    def test_edit_restores_hint_and_keeps_label(self):
        self.app.open_path(fx("a.txt"))
        self.app.text.insert("1.0", "x")
        self.root.update()
        self.assertEqual(self.app.rows(), (gui.IDLE, ""))
        self.assertEqual(self.label(), "a.txt")

    def test_cancelled_pick_changes_nothing(self):
        self.app.open_path(fx("a.txt"))
        self.app.ask_path = lambda **kw: ""
        self.app.on_open()
        self.assertEqual(self.app.rows(), ("3 words", "in a.txt"))
        self.assertEqual(self.label(), "a.txt")

    def test_picked_file_counts(self):
        self.app.ask_path = lambda **kw: fx("b.txt")
        self.app.on_open()
        self.assertEqual(self.app.rows(), ("2 words", "in b.txt"))
        self.assertEqual(self.app.text.get("1.0", "end-1c"), "")  # the picker never fills the text area

    def test_tab_order(self):
        def walk(w):
            for child in w.winfo_children():
                yield child
                yield from walk(child)

        stops = [w for w in walk(self.root) if str(w.cget("takefocus")) == "1"]
        self.assertEqual(stops, [self.app.open_button, self.app.text, self.app.count_button])


if __name__ == "__main__":
    unittest.main()
