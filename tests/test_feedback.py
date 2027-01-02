# SPDX-License-Identifier: GPL-3.0-or-later

import json
import re
import subprocess
import sys
import unittest
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
from urllib.parse import quote

from PIL import Image

import feedback
from page import build


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.src, self.out = self.root / "rounds", self.root / "journal"
        scene = self.src / "RF (35)"
        scene.mkdir(parents=True)
        self.png = scene / "01.png"
        Image.new("RGB", (2400, 1200)).save(self.png)
        self.manifest = scene / "rounds.json"
        self.manifest.write_text(
            json.dumps(
                [
                    {
                        "n": 1,
                        "file": "01.png",
                        "stage": "look",
                        "cam": "hero",
                        "note": "",
                        "lint": [],
                    }
                ]
            )
        )
        build(self.src, self.out)
        self.index = self.out / "index.html"
        self.images = feedback._registry(self.index.read_text())
        self.image = self.images["img/RF (35)-01.jpg"]
        self.row = dict(
            self.image,
            box=[0.25, 0.125, 0.5, 0.75],
            pixels=[0] * 4,
            text="  窗框偏厚 <b>  ",
        )
        self.data = {"version": 1, "comments": [self.row]}

    def read(self, *args):
        return json.loads(
            subprocess.check_output(
                [sys.executable, feedback.__file__, "read", self.out, *args]
            )
        )

    def test_offline_export_crops_original_and_checks_version(self):
        self.assertNotIn('<meta name="ctf-inbox"', self.index.read_text())
        export = self.root / "copy.json"
        export.write_text(json.dumps(self.data))
        row = self.read("--input", export, "--originals", self.src)
        self.assertEqual(row["pixels"], [600, 150, 1200, 900])
        self.assertEqual(row["file"], "RF (35)/01.png")
        self.assertEqual(row["text"], "窗框偏厚 <b>")
        with Image.open(row["crop"]) as im:
            self.assertEqual(im.size, (600, 750))
        Image.new("RGB", (2400, 1200), "blue").save(self.png)
        with self.assertRaisesRegex(ValueError, "changed"):
            feedback._checked_image(self.src, self.row, original=True)
        build(self.src, self.out)
        with self.assertRaisesRegex(ValueError, "changed"):
            feedback.validate(self.data, feedback._registry(self.index.read_text()))

    def test_reject_unbound_and_invalid_notes(self):
        for change in (
            {"file": "../test.png"},
            {"image": "other.jpg"},
            {"sha256": "x"},
            {"cam": "side"},
            {"text": "  "},
            {"text": "x" * 2001},
            {"box": [1, 0, 0, 1]},
            {"box": [0, 0, float("nan"), 1]},
            {"box": [False, 0, 1, 1]},
            {"box": [0, 0, 1, 1.001]},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                feedback.validate(
                    {"version": 1, "comments": [dict(self.row, **change)]}, self.images
                )
        for rows in ([], None, [self.row] * 201):
            with self.assertRaises(ValueError):
                feedback.validate({"version": 1, "comments": rows}, self.images)

    def test_protect_inbox_and_assets(self):
        feedback.inbox(self.out).symlink_to(self.src, target_is_directory=True)
        with self.assertRaises(ValueError):
            feedback.save(self.out, self.data)
        preview = self.out / self.row["image"]
        preview.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            feedback._checked_image(self.out, self.row)
        preview.unlink()
        preview.symlink_to(self.png)
        with self.assertRaises(ValueError):
            feedback._asset(self.out, self.row["image"])

    def test_cli_rejects_invalid_sources_before_opening_inbox(self):
        gallery_link = self.root / "linked-gallery"
        image_link = self.root / "linked.png"
        gallery_link.symlink_to(self.out, target_is_directory=True)
        image_link.symlink_to(self.png)
        for target, options, message in (
            (gallery_link, [], "symlink"),
            (image_link, [], "symlink"),
            (self.png, ["--originals", self.src], "gallery directory"),
            (self.out, ["--originals", self.root / "missing"], "regular directory"),
            (self.out, ["--originals", gallery_link], "regular directory"),
            (self.out, ["--originals", self.png], "regular directory"),
        ):
            for action in (
                ["serve", target, "--once", "--timeout", "1"],
                ["read", target],
            ):
                with self.subTest(action=action, options=options):
                    result = subprocess.run(
                        [sys.executable, feedback.__file__, *action, *options],
                        check=False,
                        text=True,
                        capture_output=True,
                        timeout=5,
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
                    self.assertIn(message, result.stderr)

    def test_failed_save_and_dangling_feedback_link(self):
        dest = feedback.inbox(self.out)
        with (
            patch.object(Path, "replace", side_effect=OSError),
            self.assertRaises(OSError),
        ):
            feedback.save(self.out, self.data)
        self.assertEqual(list(dest.iterdir()), [])
        (dest / "draft.json").symlink_to(self.root / "missing")
        with self.assertRaisesRegex(ValueError, "symlink"):
            feedback._state(self.out, self.images)

    def test_bad_second_original_leaves_no_read_output_or_crops(self):
        second = self.png.with_name("02.png")
        second.write_bytes(self.png.read_bytes())
        rounds = json.loads(self.manifest.read_bytes())
        rounds.append(dict(rounds[0], n=2, file=second.name))
        self.manifest.write_text(json.dumps(rounds))
        build(self.src, self.out)
        images = feedback._registry(self.index.read_text())
        rows = [dict(im, box=self.row["box"], text="note") for im in images.values()]
        feedback.save(self.out, {"version": 1, "comments": rows})
        second.write_bytes(b"changed")
        result = subprocess.run(
            [
                sys.executable,
                feedback.__file__,
                "read",
                self.out,
                "--originals",
                self.src,
            ],
            check=False,
            text=True,
            capture_output=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("changed", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(list(feedback.inbox(self.out).glob("crops-*")), [])

    def test_local_round_trip_keeps_feedback_out_of_published_files(self):
        archive = self.manifest.read_bytes()
        inventory = (self.out / ".claytoframe.json").read_bytes()
        with feedback.server(self.out, once=True, originals=self.src) as httpd:
            thread = Thread(target=httpd.serve_forever, args=(0.02,), daemon=True)
            thread.start()
            host = "127.0.0.1:" + str(httpd.server_port)

            session = "old-review"

            def request(path, body=None, origin="http://" + host):
                conn = HTTPConnection(host, timeout=3)
                try:
                    conn.request(
                        "GET" if body is None else "POST",
                        path,
                        body,
                        {
                            "Content-Type": "application/json",
                            "Origin": origin,
                            "X-CTF-Session": session,
                        },
                    )
                    resp = conn.getresponse()
                    return resp.status, resp.read()
                finally:
                    conn.close()

            try:
                html = request("/")[1].decode()
                self.assertIn('<meta name="ctf-inbox"', html)
                self.assertEqual(request("/feedback/state", "{}")[0], 403)
                session = re.search(
                    r'<meta name="ctf-session" content="([^"]+)">', html
                )[1]
                self.assertEqual(request("/" + quote(self.row["image"]))[0], 200)
                self.assertEqual(request("/.claytoframe.json")[0], 404)
                data = json.dumps(dict(self.data, revision=""))
                self.assertEqual(
                    request("/feedback", data, "https://example.org")[0], 403
                )
                self.assertEqual(request("/index.html", data)[0], 403)
                self.assertEqual(request("/feedback", '{"revision":""}')[0], 400)
                self.assertFalse(feedback.inbox(self.out).exists())
                status, draft = request("/feedback/sync", data)
                self.assertEqual(status, 201)
                self.assertTrue(thread.is_alive())
                self.assertIsNone(httpd.batch)
                self.assertEqual(request("/feedback", '{"revision":""}')[0], 409)
                submit = json.dumps({"revision": json.loads(draft)["revision"]})
                original = self.png.read_bytes()
                self.png.write_bytes(b"changed")
                self.assertEqual(request("/feedback", submit)[0], 400)
                self.png.write_bytes(original)
                with patch.object(Image.Image, "save", side_effect=OSError):
                    self.assertEqual(request("/feedback", submit)[0], 500)
                self.assertIsNone(httpd.batch)
                self.assertIsNone(httpd.output)
                self.assertEqual(
                    list(feedback.inbox(self.out).iterdir()),
                    [feedback._live(self.out, self.images)],
                )
                status, receipt = request("/feedback", submit)
                self.assertEqual(status, 201)
                with Image.open(json.loads(httpd.output)["crop"]) as crop:
                    self.assertEqual(crop.size, (600, 750))
                thread.join(2)
                self.assertFalse(thread.is_alive())
            finally:
                httpd.shutdown()
        name = json.loads(receipt)["batch"]
        self.assertTrue(name.startswith("submitted-"))
        self.assertIsNone(feedback._latest(self.out, {}))
        self.assertEqual(
            json.loads((feedback.inbox(self.out) / name).read_bytes()), httpd.batch
        )
        row = self.read("--crops")
        self.assertEqual(row["cam"], "hero")
        self.assertEqual(row["pixels"], [600, 150, 1200, 900])
        with Image.open(row["crop"]) as im:
            self.assertEqual(im.size, (350, 438))
        self.assertEqual(archive, self.manifest.read_bytes())
        self.assertEqual(inventory, (self.out / ".claytoframe.json").read_bytes())
        self.assertNotIn("窗框偏厚", self.index.read_text())


class StandaloneFeedbackTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.image = self.root / "test (A) #1 中文.png"
        Image.new("RGB", (400, 200), "red").save(self.image)

    def test_wait_command_returns_only_submitted_notes_and_crops(self):
        self.check_submission()

    def test_submit_next_round_uses_current_render(self):
        previous = self.root / "before.png"
        Image.new("RGB", (400, 200), "blue").save(previous)
        self.check_submission(previous)

    def check_submission(self, previous=None):
        # Act as a CLI agent. The link is available before the command completes.
        with subprocess.Popen(
            [
                sys.executable,
                feedback.__file__,
                "serve",
                self.image,
                *(["--previous", previous] if previous else []),
                "--once",
                "--crops",
                "--timeout",
                "10",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        ) as proc:
            try:
                url = proc.stdout.readline().strip()
                self.assertTrue(url.startswith("http://127.0.0.1:"))
                conn = HTTPConnection(url.rstrip("/").split("//")[1], timeout=3)
                self.addCleanup(conn.close)
                conn.request("GET", "/")
                html = conn.getresponse().read().decode()
                session = re.search(
                    r'<meta name="ctf-session" content="([^"]+)">', html
                )[1]
                headers = {
                    "Content-Type": "application/json",
                    "Origin": url.rstrip("/"),
                    "X-CTF-Session": session,
                }
                im = next(iter(feedback._registry(html).values()))
                row = dict(im, box=[0, 0.25, 0.5, 0.75], text="调整反光")
                conn.request(
                    "POST",
                    "/feedback/sync",
                    json.dumps({"version": 1, "comments": [row], "revision": ""}),
                    headers,
                )
                revision = json.loads(conn.getresponse().read())["revision"]
                self.assertIsNone(proc.poll())
                conn.request(
                    "POST", "/feedback", json.dumps({"revision": revision}), headers
                )
                self.assertEqual(conn.getresponse().status, 201)
                output, err = proc.communicate(timeout=4)
                self.assertEqual(proc.returncode, 0, err)
                result = json.loads(output)
                self.assertEqual(result["text"], row["text"])
                self.assertEqual(result["source_path"], str(self.image.resolve()))
                if previous:
                    self.assertEqual(result["paired_path"], str(previous.resolve()))
                with Image.open(result["crop"]) as crop:
                    self.assertEqual(crop.size, (200, 100))
                    self.assertEqual(crop.getpixel((0, 0)), (255, 0, 0))
            finally:
                if proc.poll() is None:
                    proc.kill()

    def test_timeout_never_delivers_saved_drafts(self):
        im = next(iter(feedback._registry(feedback.standalone(self.image)[0]).values()))
        batch = {
            "version": 1,
            "comments": [dict(im, box=[0, 0, 1, 1], text="old draft")],
        }
        feedback.save(self.image, batch)
        result = subprocess.run(
            [
                sys.executable,
                feedback.__file__,
                "serve",
                self.image,
                "--once",
                "--timeout",
                "1",
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
        self.assertEqual(result.returncode, 124, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        self.assertIn("Timed out", result.stderr)

    def start(self, target, **kwargs):
        server = feedback.server(target, **kwargs)
        thread = Thread(target=server.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join, 2)
        self.addCleanup(server.shutdown)
        host = f"127.0.0.1:{server.server_port}"

        def request(url, data=None, origin="http://" + host):
            c = HTTPConnection(host, timeout=3)
            try:
                body = None if data is None else json.dumps(data)
                c.request(
                    "GET" if body is None else "POST",
                    url,
                    body,
                    {"Content-Type": "application/json", "Origin": origin},
                )
                response = c.getresponse()
                return response.status, response.read()
            finally:
                c.close()

        return request

    def test_single_image_bilingual_save_restore_conflict_clear(self):
        request = self.start(self.image, lang="zh-CN", title="</script> ' &")
        status, body = request("/")
        self.assertEqual(status, 200)
        html = body.decode()
        self.assertIn('<html lang="zh-CN">', html)
        self.assertIn("&lt;/script&gt;", html)
        self.assertIn("整图评价", html)
        self.assertIn("Whole image", html)
        self.assertIn("data-marking", html)
        images = feedback._registry(html)
        self.assertEqual(len(images), 1)
        image = next(iter(images.values()))
        self.assertNotIn("pair", image)
        self.assertEqual(
            request("/" + quote(image["image"]))[1], self.image.read_bytes()
        )
        self.assertEqual(request("/feedback/state")[0], 404)
        self.assertEqual(
            request("/feedback/state", {}, "https://other.invalid")[0], 403
        )
        self.assertEqual(
            json.loads(request("/feedback/state", {})[1]),
            {"revision": "", "comments": []},
        )
        pin = dict(
            image,
            kind="point",
            point=[0.5, 0.75],
            box=[0.45, 0.65, 0.55, 0.85],
            text="确认位置",
            point_pixels=[8, 4],
        )
        whole = dict(image, kind="whole", box=[0, 0, 1, 1], text="Check lighting")
        sync = "/feedback/sync"
        data = {"version": 1, "revision": "", "comments": [pin, whole]}
        self.assertEqual(request(sync, data, "https://other.invalid")[0], 403)
        status, receipt = request(sync, data)
        self.assertEqual(status, 201)
        state = json.loads(request("/feedback/state", {})[1])
        self.assertEqual(state["revision"], json.loads(receipt)["revision"])
        self.assertEqual(state["comments"][0]["point_pixels"], [200, 150])
        self.assertEqual(state["comments"][1]["pixels"], [0, 0, 400, 200])
        self.assertEqual(request(sync, dict(data, comments=[]))[0], 409)
        self.assertEqual(request("/" + json.loads(receipt)["batch"])[0], 404)
        self.assertNotIn("确认位置", request("/")[1].decode())
        read = [sys.executable, feedback.__file__, "read", self.image, "--crops"]
        rows = [json.loads(line) for line in subprocess.check_output(read).splitlines()]
        self.assertEqual([r["text"] for r in rows], ["确认位置", "Check lighting"])
        self.assertEqual(rows[0]["source_path"], str(self.image.resolve()))
        with Image.open(rows[1]["crop"]) as crop:
            self.assertEqual(crop.size, (400, 200))
        self.assertEqual(
            request(sync, dict(data, revision=state["revision"], comments=[]))[0], 201
        )
        self.assertEqual(json.loads(request("/feedback/state", {})[1])["comments"], [])
        self.assertEqual(subprocess.check_output(read), b"")
        self.assertEqual(len(list(feedback.inbox(self.image).glob("*.json"))), 1)

    def test_image_edition_and_point_validation(self):
        request = self.start(self.image)
        images = feedback._registry(request("/")[1].decode())
        image = next(iter(images.values()))
        row = dict(image, kind="point", box=[0.4, 0.2, 0.6, 0.8], text="spot")
        for bad in ([0, 0], [False, 0.4], "0.5,0.3", [0.5], None):
            with self.assertRaises(ValueError):
                feedback.validate(
                    {"version": 1, "comments": [dict(row, point=bad)]}, images
                )
        for kind in ("whole", "invalid"):
            with self.assertRaises(ValueError):
                feedback.validate(
                    {"version": 1, "comments": [dict(row, kind=kind)]}, images
                )
        data = {"version": 1, "revision": "", "comments": [dict(row, point=[0.5, 0.5])]}
        self.assertEqual(request("/feedback/sync", data)[0], 201)
        Image.new("RGB", (400, 200), "blue").save(self.image)
        self.assertEqual(request("/" + quote(image["image"]))[0], 404)
        data["revision"] = json.loads(request("/feedback/state", {})[1])["revision"]
        self.assertEqual(request("/feedback/sync", data)[0], 400)
        new = self.start(self.image)
        self.assertEqual(json.loads(new("/feedback/state", {})[1])["comments"], [])

    def test_previous_version_is_readonly_and_binds_the_review(self):
        old = self.root / "old.png"
        Image.new("RGB", (400, 200), "blue").save(old)
        request = self.start(self.image, previous=old)
        html = request("/")[1].decode()
        self.assertEqual(html.count("<img data-ctf "), 1)
        self.assertIn('id="split"', html)
        self.assertNotIn('id="ctf-bar" data-marking', html)
        current, previous = feedback._registry(html).values()
        self.assertEqual(current["pair"], previous["image"])
        self.assertEqual(request("/" + previous["image"])[1], old.read_bytes())
        note = {"box": [0.25, 0.25, 0.75, 0.75], "text": "Lower the red dot"}
        data = {"version": 1, "comments": [dict(previous, **note)], "revision": ""}
        self.assertEqual(request("/feedback/sync", data)[0], 400)
        data["comments"] = [dict(current, **note)]
        self.assertEqual(request("/feedback/sync", data)[0], 201)
        read = [
            sys.executable,
            feedback.__file__,
            "read",
            self.image,
            "--previous",
            old,
        ]
        self.assertEqual(
            json.loads(subprocess.check_output(read))["pixels"], [100, 50, 300, 150]
        )
        # Replacing either render starts a separate review, even at the same URL.
        Image.new("RGB", (400, 200), "green").save(old)
        rebuilt = self.start(self.image, previous=old)
        self.assertEqual(json.loads(rebuilt("/feedback/state", {})[1])["comments"], [])
        self.assertEqual(rebuilt("/feedback/sync", data)[0], 400)

    def test_previous_version_requires_aligned_pair(self):
        old = self.root / "old.png"
        Image.new("RGB", (200, 400), "blue").save(old)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            feedback.standalone(self.image, previous=old)
        with self.assertRaisesRegex(ValueError, "reference"):
            feedback.standalone(self.image, previous=old, reference=old)
        Image.new("RGB", (400, 200), "blue").save(old)
        out = self.root / "comparison"
        feedback.build(self.image, out, previous=old)
        self.assertEqual((out / "previous" / old.name).read_bytes(), old.read_bytes())

    def test_reference_with_same_filename_and_offline_export(self):
        reference = self.root / "other" / self.image.name
        reference.parent.mkdir()
        Image.new("RGB", (70, 42), "blue").save(reference)
        out = self.root / "offline"
        feedback.build(self.image, out, reference=reference)
        with self.assertRaises(FileExistsError):
            feedback.build(self.image, out)
        html = (out / "index.html").read_text(encoding="utf-8")
        self.assertNotIn('<meta name="ctf-inbox"', html)
        self.assertNotIn(str(self.root), html)
        registry = feedback._registry(html)
        model, ref = registry.values()
        self.assertEqual(model["pair"], ref["image"])
        self.assertEqual(ref["pair"], model["image"])
        self.assertEqual(feedback._checked_image(out, ref), reference.read_bytes())
        export = self.root / "notes.json"
        data = {
            "version": 1,
            "comments": [
                dict(ref, kind="whole", box=[0, 0, 1, 1], text="Keep this shape")
            ],
        }
        export.write_text(json.dumps(data))
        args = [
            sys.executable,
            feedback.__file__,
            "read",
            self.image,
            "--reference",
            reference,
            "--input",
            export,
            "--crops",
        ]
        row = json.loads(subprocess.check_output(args))
        self.assertEqual(row["source_path"], str(reference.resolve()))
        self.assertEqual(row["paired_path"], str(self.image.resolve()))
        with Image.open(row["crop"]) as crop:
            self.assertEqual(crop.size, (70, 42))
        self.assertEqual(
            self.start(self.image, reference=reference)("/" + quote(ref["image"]))[1],
            reference.read_bytes(),
        )

    def test_failed_offline_build_leaves_no_partial_page(self):
        out = self.root / "offline"
        broken = self.root / "bad.jpg"
        Image.new("RGB", (512, 512)).save(broken)
        data = broken.read_bytes()
        broken.write_bytes(data[: len(data) // 2])
        before = set(self.root.iterdir())
        with self.assertRaises(OSError):
            feedback.build(self.image, out, reference=broken)
        self.assertEqual(set(self.root.iterdir()), before)
        out.mkdir()
        with self.assertRaises(FileExistsError):
            feedback.build(self.image, out)
        self.assertEqual(list(out.iterdir()), [])

    def test_exif_orientation_used_for_points_and_crops(self):
        path = self.root / "rotated.jpg"
        exif = Image.Exif()
        exif[274] = 6
        Image.new("RGB", (80, 40)).save(path, exif=exif)
        html, _ = feedback.standalone(path)
        image = next(iter(feedback._registry(html).values()))
        self.assertEqual(image["size"], [40, 80])
        data = {
            "version": 1,
            "comments": [dict(image, kind="whole", box=[0, 0, 1, 1], text="test")],
        }
        export = self.root / "rotated.json"
        export.write_text(json.dumps(data))
        row = json.loads(
            subprocess.check_output(
                [
                    sys.executable,
                    feedback.__file__,
                    "read",
                    path,
                    "--input",
                    export,
                    "--crops",
                ]
            )
        )
        with Image.open(row["crop"]) as crop:
            self.assertEqual(crop.size, (40, 80))
