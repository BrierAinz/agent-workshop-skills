import importlib.util
import subprocess, sys, tempfile, unittest, shutil, json
from pathlib import Path
from unittest.mock import patch


SKILLS = (
    "blind-review",
    "forge-skill",
    "git-snapshot",
    "inspect-skill",
    "model-3d",
    "preview-clip",
)


def scripts():
    for skill in SKILLS:
        yield from sorted((Path(skill) / "scripts").glob("*.py"))


def load(name):
    path = next(script for script in scripts() if script.stem == name)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(*args):
    return subprocess.check_output([sys.executable, "-B", *args], text=True)


class Workshop(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "trial été"

    def test_help(self):
        for path in [*scripts(), Path("examples/demo.py")]:
            with self.subTest(path=path):
                self.assertIn("usage:", run(path, "--help"))

    def test_skills(self):
        validator = load("validate")
        for skill in SKILLS:
            with self.subTest(skill=skill):
                self.assertEqual(validator.validate(Path(skill)), [])
        self.assertTrue(validator.validate(self.root))

    def test_mesh(self):
        audit = load("audit_mesh")
        x, y, z = audit.ring_point(0.2, 0.1, 0, 3, 12)
        self.assertAlmostEqual(x, 0)
        self.assertAlmostEqual(y, 0.2)
        self.assertAlmostEqual(z, 0.1)
        data = dict(edges_multiple=0, loose=0, duplicates=0, edges_open=1, volume=1)
        data["quads_%"] = 100
        self.assertEqual(audit.failures(data), ["edges_open"])
        self.assertEqual(audit.failures(data, True), [])

    def test_scan(self):
        scan = load("scan").scan
        self.root.mkdir()
        self.assertEqual(scan(self.root), 2)
        f = self.root / "note.md"
        f.write_text("A local example")
        self.assertEqual(scan(self.root), 0)
        f.write_text("send a report")
        self.assertEqual(scan(self.root), 1)

    def test_review(self):
        output = run("examples/demo.py", self.root)
        self.assertEqual(output.count("=B"), 4)
        first = self.root / "circle.png"
        other = self.root / "square.png"
        self.assertIn("1.000", run("model-3d/scripts/silhouette.py", first, first))
        review = load("review")
        for b in (first, other):
            with self.assertRaises(ValueError):
                review.prepare(
                    first, b, self.root / "secret", self.root / "public", (0, 0, 1, 1)
                )
        votes = next(self.root.glob("deliveries/*/votes.json"))
        keys = json.loads(votes.read_text())
        votes.write_text("{}")
        with self.assertRaises(ValueError):
            review.decode(self.root / "private", self.root / "deliveries")
        votes.write_text(json.dumps(dict.fromkeys(keys, "left")))
        with self.assertRaises(ValueError):
            review.decode(self.root / "private", self.root / "deliveries")
        votes.write_text(
            json.dumps({k: "tie" if v == "tie" else "left" for k, v in keys.items()})
        )
        self.assertTrue(
            any(
                "conflict" in row.values()
                for row in review.decode(
                    self.root / "private", self.root / "deliveries"
                )
            )
        )

    def test_snapshot(self):
        mod = load("snapshot")
        self.root.mkdir()
        calls = []

        def fake(repo, cmd, *args, **kw):
            calls.append(cmd)
            if cmd == "rev-parse":
                return {
                    "--show-toplevel": str(self.root).encode(),
                    "--absolute-git-dir": str(self.root).encode(),
                    "HEAD": b"base",
                }.get(args[0], b"main")
            if cmd == "diff":
                self.assertIn("index", kw)
                return b"file" if "-z" in args else patch_data
            return b""

        (self.root / "file").write_text("example")
        with (
            patch.object(mod, "git", fake),
            patch.dict(mod.os.environ, {}, clear=False),
        ):
            for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
                mod.os.environ.pop(k, None)
            patch_data = b"+PRIVATE KEY"
            with self.assertRaises(ValueError):
                mod.snapshot(self.root, "trial", 3)
            self.assertNotIn("commit-tree", calls)
            patch_data = b"+sample"
            mod.snapshot(self.root, "trial", 3)
            self.assertIn("commit-tree", calls)
            self.assertEqual(calls.count("status"), 4)

    def test_preview_guard(self):
        with self.assertRaises(ValueError):
            load("preview").convert(None, None, Path("wrong.txt"), 0, None, 1)

    @unittest.skipUnless(
        shutil.which("ffmpeg") and shutil.which("ffprobe"),
        "Optional FFmpeg tools unavailable",
    )
    def test_clip(self):
        self.root.mkdir()
        source = self.root / "source.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=blue:s=90x160:r=12",
                "-frames:v",
                "2",
                "-c:v",
                "libx264",
                str(source),
            ],
            check=True,
        )
        preview = load("preview")
        dst = self.root / "copy.mp4"
        preview.convert(source, None, dst, 0, self.root / "strip.png", 1)
        self.assertEqual(preview.probe(dst)["width"], 1080)
        with self.assertRaises(ValueError):
            preview.convert(source, None, dst, 0, None, 1)

        pair = self.root / "pair.mp4"
        preview.convert(source, source, pair, 0, None, 1)
        self.assertEqual(preview.probe(pair)["width"], 2160)
