"""Exercise the CLI sync and browser server as separate processes."""
from html import unescape
from http.client import HTTPConnection
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent


class BrowserWorkflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "docs"
        self.root.mkdir()
        self.db = self.root.parent / "index.db"
        self.doc = self.root / "handover & returns.md"
        self.doc.write_text("intro\n" * 24 + "Handover scan pending\nUse <sample> & verify.\n")
        self.sync()
        server = subprocess.Popen([sys.executable, str(HERE / "browse.py"), "--db",
                                   str(self.db), "--port", "0"], stdout=subprocess.PIPE, text=True)
        def stop():
            server.terminate()
            server.wait(timeout=5)
            server.stdout.close()
        self.addCleanup(stop)
        self.base = server.stdout.readline().strip().removeprefix("Open ").rstrip("/")
        self.assertTrue(self.base.startswith("http://127.0.0.1:"))

    def sync(self, check=True):
        return subprocess.run([sys.executable, str(HERE / "indexer.py"), "--db",
                               str(self.db), "sync", str(self.root)], capture_output=True, check=check)

    def get(self, path):
        with urlopen(self.base + path, timeout=3) as response:
            return response.read().decode()

    def citation(self):
        results = self.get("/?q=handover")
        return unescape(re.search(r'href="(/passage\?[^"]+)"', results)[1])

    def status(self, path, expected):
        with self.assertRaises(HTTPError) as raised:
            self.get(path)
        self.assertEqual(raised.exception.code, expected)
        raised.exception.close()

    def test_read_cited_lines_across_failed_and_successful_sync(self):
        link = self.citation()
        page = self.get(link)
        self.assertIn("Lines 25–26", page)
        self.assertIn("Use &lt;sample&gt; &amp; verify.", page)
        self.doc.write_text("Handover moved to a new procedure")
        bad = self.root / "z.txt"
        bad.write_bytes(bytes([255]))
        self.assertNotEqual(self.sync(check=False).returncode, 0)
        self.assertEqual(self.get(link), page)
        bad.unlink()
        self.sync()
        self.status(link, 410)
        replacement = self.citation()
        self.assertIn("new procedure", self.get(replacement))
        self.doc.unlink()
        self.sync()
        self.status(replacement, 410)
        self.assertIn("No passages matched", self.get("/?q=handover"))

    def test_invalid_query_and_host(self):
        self.status("/passage?line=-1", 400)
        self.status("/?q=" + "a" * 513, 400)
        self.status("/?q=a&q=b", 400)
        conn = HTTPConnection(self.base.split("//")[1], timeout=3)
        self.addCleanup(conn.close)
        conn.request("GET", "/?q=handover", headers={"Host": "unknown.example"})
        self.assertEqual(conn.getresponse().status, 403)
