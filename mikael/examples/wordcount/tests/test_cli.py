import os
import subprocess
import sys
import tempfile
import unittest

from wordcount.cli import choose

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join("tests", "fixtures")


def run(*args, stdin=b""):
    p = subprocess.run([sys.executable, "-m", "wordcount", *args], cwd=ROOT, input=stdin, capture_output=True)
    return p.stdout.decode().splitlines(), p.stderr.decode().splitlines(), p.returncode


def fx(name):
    return os.path.join(FIX, name)


class Console:
    def isatty(self):
        return True


class Pipe:
    def isatty(self):
        return False


class CliTest(unittest.TestCase):
    def test_1_one_file(self):
        self.assertEqual(run(fx("a.txt")), ([f"3 {fx('a.txt')}"], [], 0))

    def test_2_punctuation_runs(self):
        self.assertEqual(run(fx("p.txt")), ([f"4 {fx('p.txt')}"], [], 0))

    def test_3_two_files_in_order(self):
        self.assertEqual(run(fx("a.txt"), fx("b.txt")), ([f"3 {fx('a.txt')}", f"2 {fx('b.txt')}"], [], 0))

    def test_4_stdin(self):
        self.assertEqual(run(stdin=b"alpha beta gamma\n"), (["3"], [], 0))

    def test_5_empty(self):
        self.assertEqual(run(fx("empty.txt")), ([f"0 {fx('empty.txt')}"], [], 0))
        self.assertEqual(run(stdin=b""), (["0"], [], 0))

    def test_6_blank(self):
        self.assertEqual(run(fx("blank.txt")), ([f"0 {fx('blank.txt')}"], [], 0))

    def test_7_missing(self):
        self.assertEqual(
            run("missing.txt"),
            ([], ["wordcount: cannot read missing.txt: No such file or directory"], 1),
        )

    def test_8_missing_in_the_middle(self):
        out, err, code = run(fx("a.txt"), "missing.txt", fx("b.txt"))
        self.assertEqual(out, [f"3 {fx('a.txt')}", f"2 {fx('b.txt')}"])
        self.assertEqual(err, ["wordcount: cannot read missing.txt: No such file or directory"])
        self.assertEqual(code, 1)

    def test_9_only_the_word_count_is_printed(self):
        out, _, _ = run(fx("a.txt"))
        self.assertEqual(out[0].split()[0], "3")
        self.assertEqual(len(out), 1)

    def test_bom_files_count_like_plain(self):
        text = "one two  three\n"
        with tempfile.TemporaryDirectory() as d:
            for name, data in {
                "u8.txt": b"\xef\xbb\xbf" + text.encode(),
                "u16.txt": b"\xff\xfe" + text.encode("utf-16-le"),
                "u16be.txt": b"\xfe\xff" + text.encode("utf-16-be"),
            }.items():
                path = os.path.join(d, name)
                with open(path, "wb") as f:
                    f.write(data)
                self.assertEqual(run(path), ([f"3 {path}"], [], 0), name)

    def test_bad_encoding(self):
        self.assertEqual(
            run(fx("bad.txt")),
            ([], [f"wordcount: cannot read {fx('bad.txt')}: not UTF-8 or UTF-16 text"], 1),
        )

    def test_bad_stdin(self):
        self.assertEqual(run(stdin=b"\x80\x81"), ([], ["wordcount: cannot read stdin: not UTF-8 or UTF-16 text"], 1))

    def test_gui_with_paths_is_usage_error(self):
        out, err, code = run("--gui", fx("a.txt"))
        self.assertEqual((out, code), ([], 2))
        self.assertTrue(err)

    def test_unknown_option_is_usage_error(self):
        self.assertEqual(run("--nope")[2], 2)

    def test_bare_double_dash_reads_stdin(self):
        self.assertEqual(run("--", stdin=b"alpha beta"), (["2"], [], 0))

    def test_choose(self):
        self.assertEqual(choose(True, [], Pipe()), "window")
        self.assertEqual(choose(False, [], None), "window")
        self.assertEqual(choose(False, [], Console()), "window")
        self.assertEqual(choose(False, [], Pipe()), "stdin")
        self.assertEqual(choose(False, ["a.txt"], Console()), "paths")


if __name__ == "__main__":
    unittest.main()
