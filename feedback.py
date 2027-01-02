# SPDX-License-Identifier: GPL-3.0-or-later
"""Embed a local review tool, collect batches on loopback and read them from an agent."""

import argparse
import hashlib
import json
import math
import mimetypes
import re
import secrets
import shutil
import sys
import tempfile
import threading
from contextlib import contextmanager
from datetime import UTC, datetime
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from string import Template
from urllib.parse import quote, unquote, urlsplit

from PIL import Image, ImageOps

KIT = Path(__file__).with_name("kit")
MAX_BYTES = 2_000_000
TAG = '<script type="application/json" id="ctf-images">'


def describe(path, preview, original, **fields):
    """Use original image coordinates even when a journal displays a thumbnail."""
    with Image.open(path) as im:
        size = list(im.size)
    with path.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    return dict(image=preview, file=original, size=size, sha256=sha, **fields)


def panel(images, *, paper=False, marking=False):
    """Inline all assets so a journal can still be opened directly from disk."""
    if not images:
        return ""
    data = json.dumps(images, separators=(",", ":")).replace("<", r"\u003c")
    template = (KIT / "feedback.html").read_text(encoding="utf-8")
    if paper:
        template = template.replace('class="ctf"', 'class="ctf paper"')
    edition = hashlib.sha256(data.encode()).hexdigest()
    bar = 'id="ctf-bar"' + (" data-marking" if marking else "")
    template = template.replace('id="ctf-bar"', f'{bar} data-edition="{edition}"')
    script = (KIT / "feedback.js").read_text(encoding="utf-8")
    return f"{TAG}{data}</script>\n{template}\n<script id='ctf-feedback'>\n{script}\n</script>"


def standalone(
    image, reference=None, lang="en", title=None, previous=None, *, copy_to=None
):
    """A review of ordinary image files, independent of Blender and rounds.json."""
    if lang not in ("en", "zh-CN"):
        raise ValueError("Expected en or zh-CN")
    if previous and reference:
        raise ValueError("Choose a previous version or a reference")
    files, items = {}, []
    for side, path in (
        ("image", image),
        ("reference", reference),
        ("previous", previous),
    ):
        if path is None:
            continue
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a regular image file: {path}")
        name = f"{side}/{path.name}"
        if "\\" in name or ":" in name:
            raise ValueError(f"Invalid image name: {path.name}")
        if copy_to is not None:
            # Inspect and hash the actual copy, even if the source changes later.
            dest = copy_to / name
            dest.parent.mkdir()
            shutil.copyfile(path, dest)
            path = dest
        with Image.open(path) as im:
            if im.format not in ("PNG", "JPEG", "WEBP") or getattr(
                im, "is_animated", False
            ):
                raise ValueError("Choose a still PNG, JPEG or WebP image")
            if Image.registered_extensions().get(path.suffix.lower()) != im.format:
                raise ValueError("Image type and extension do not match")
            # Still reject truncated images. Reading EXIF alone can't detect them.
            im.load()
            rotated = im.getexif().get(274) in (5, 6, 7, 8)
        item = describe(path, name, name, side=side, label=path.name)
        if rotated:
            item["size"].reverse()
        files[name] = path
        items.append(item)
    if previous and items[0]["size"] != items[1]["size"]:
        raise ValueError("The previous version must have the same displayed dimensions")
    if reference or previous:
        items[0]["pair"] = items[1]["image"]
        items[1]["pair"] = items[0]["image"]
    figures = []
    overlay = ""
    if previous:
        old = items[1]
        old["readonly"] = True
        items[0]["previous_sha256"] = old["sha256"]
        w, h = old["size"]
        overlay = (
            f'<div id="wipe" style="--ratio:{w / h};--split:50%">'
            f'<img src="{quote(old["image"])}" alt="{escape(old["label"])}" draggable="false">'
            '<span class="edge" aria-hidden="true">↔</span>'
            '<span id="before-label"></span><span id="after-label"></span>'
            '<input type="range" id="split" min="0" max="100" value="50" step="0.1"></div>'
        )
    for item in reversed(items[:1] if previous else items):
        source = quote(item["image"])
        figures.append(
            f'<figure class="{item["side"]}"><figcaption>'
            f'<strong data-role="{item["side"]}"></strong>'
            f"<span>{item['size'][0]} × {item['size'][1]}</span></figcaption>"
            f'<div class="frame"><div class="sheet"><img data-ctf src="{source}" '
            f'alt="{escape(item["label"])}" draggable="false">{overlay}</div></div></figure>'
        )
    html = Template((KIT / "review.html").read_text(encoding="utf-8")).substitute(
        lang=lang,
        title=escape(title or image.stem),
        figures="".join(figures),
        feedback=panel(items, paper=True, marking=not previous),
    )
    return html, files


def build(image, out, **options):
    """Publish an offline copy to a new directory. Never replace existing work."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "review"
        stage.mkdir()
        html, _ = standalone(image, copy_to=stage, **options)
        (stage / "index.html").write_text(html, encoding="utf-8")
        if out.exists() or out.is_symlink():
            raise FileExistsError(f"Output already exists: {out}")
        stage.rename(out)


def _page(root, originals=None, **options):
    if originals is not None:
        if root.is_file():
            raise ValueError("--originals requires a gallery directory")
        if originals.is_symlink() or not originals.is_dir():
            raise ValueError(f"--originals requires a regular directory: {originals}")
    if root.is_file():
        return standalone(root, **options)
    if options.get("reference") or options.get("previous"):
        raise ValueError("--reference and --previous require an image file")
    return _asset(root, "index.html").read_text(encoding="utf-8"), {}


def _asset(root, name):
    if root.is_symlink():
        raise ValueError("Expected a local directory")
    parts = name.split("/")
    if any(p in {"", ".", ".."} or "\\" in p or ":" in p for p in parts):
        raise ValueError("Invalid image path")
    path = root
    for part in parts:
        path = path / part
        if path.is_symlink():
            raise ValueError("Expected a local file")
    if not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Missing gallery file")
    return path


def _registry(html):
    _, tag, rest = html.partition(TAG)
    if not tag:
        raise ValueError("Rebuild the gallery to enable feedback")
    images = json.loads(rest.split("</script>", 1)[0])
    return {im["image"]: im for im in images}


def _checked_image(root, item, original=False, files=None):
    """Reject images replaced since the page was built, even with the same filename."""
    name = item["file" if original else "image"]
    expected = (
        item["sha256"] if original else item.get("preview_sha256", item["sha256"])
    )
    path = files[name] if files else _asset(root, name)
    if path.is_symlink():
        raise ValueError("Expected a local file")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Image changed since the page was built: {name}")
    return data


def _check_sources(root, images, batch, files, originals=None):
    names = {row["image"] for row in batch["comments"]}
    pairs = {row["pair"] for row in batch["comments"] if row.get("pair") in images}
    for name in names | pairs:
        _checked_image(root, images[name], files=files)
    # Annotated originals are checked when cropping the exact bytes in report().
    if originals is not None:
        for name in pairs - names:
            _checked_image(originals, images[name], original=True)


def validate(data, images, *, allow_empty=False):
    """Only accept comments bound to an image from this edition of the page."""
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("Unsupported feedback version")
    rows = data.get("comments")
    if not isinstance(rows, list) or not (0 if allow_empty else 1) <= len(rows) <= 200:
        raise ValueError("Expected 1–200 comments")
    result = []
    for row in rows:
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("image"), str)
            or not row["image"]
        ):
            raise ValueError("Expected an image")
        original = images.get(row["image"])
        if not original or any(row.get(k) != v for k, v in original.items()):
            raise ValueError("Image changed or is not in this gallery")
        if original.get("readonly"):
            raise ValueError("Mark the new render, not the previous version")
        text, box = row.get("text"), row.get("box")
        if not isinstance(text, str) or not 1 <= len(text.strip()) <= 2000:
            raise ValueError("Expected a non-empty comment of at most 2000 characters")
        if not (
            isinstance(box, list)
            and len(box) == 4
            and all(type(v) in (float, int) and 0 <= v <= 1 for v in box)
            and box[0] < box[2]
            and box[1] < box[3]
        ):
            raise ValueError("Invalid box")
        w, h = original["size"]
        pixels = [
            math.floor(box[0] * w),
            math.floor(box[1] * h),
            math.ceil(box[2] * w),
            math.ceil(box[3] * h),
        ]
        item = dict(original, box=box, pixels=pixels, text=text.strip())
        kind = row.get("kind", "box")
        if kind not in ("box", "point", "whole"):
            raise ValueError("Unknown annotation type")
        if kind == "whole" and box != [0, 0, 1, 1]:
            raise ValueError("Expected the whole image")
        if kind == "point":
            point = row.get("point")
            if not (
                isinstance(point, list)
                and len(point) == 2
                and all(
                    type(v) in (float, int) and box[j] <= v <= box[j + 2]
                    for j, v in enumerate(point)
                )
            ):
                raise ValueError("Invalid point")
            item["point"] = point
            item["point_pixels"] = [
                min(limit - 1, math.floor(v * limit)) for v, limit in zip(point, (w, h))
            ]
        if kind != "box":
            item["kind"] = kind
        result.append(item)
    return {"version": 1, "comments": result}


def inbox(root):
    return root.with_name(root.name + ".feedback")


def save(root, batch, *, live=None, submitted=False):
    dest = inbox(root)
    if dest.is_symlink():
        raise ValueError("Feedback folder cannot be a symlink")
    dest.mkdir(exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ-")
    if submitted:
        stamp = "submitted-" + stamp
    raw = json.dumps(batch, ensure_ascii=False, indent=2).encode("utf-8")
    with tempfile.NamedTemporaryFile(
        dir=dest, prefix=stamp, delete_on_close=False
    ) as tmp:
        tmp.write(raw)
        tmp.close()
        path = live or Path(tmp.name + ".json")
        Path(tmp.name).replace(path)
    return path, hashlib.sha256(raw).hexdigest()


def report(root, batch, crops=None, originals=None, files=None):
    """Prepare the entire JSONL response before exposing any records."""
    rows, groups = [], {}
    for number, item in enumerate(batch["comments"], 1):
        row = dict(item, number=number)
        if files:
            row["source_path"] = str(files[item["image"]].resolve())
            if item.get("pair"):
                row["paired_path"] = str(files[item["pair"]].resolve())
        rows.append(row)
        if crops:
            groups.setdefault(item["image"], []).append(row)
    if crops:
        from kit.review import _crop

        # Decode each image once without keeping the entire gallery in memory.
        for group in groups.values():
            data = _checked_image(
                originals or root, group[0], original=originals is not None, files=files
            )
            with Image.open(BytesIO(data)) as im:
                ImageOps.exif_transpose(im, in_place=True)
                for row in group:
                    target = crops / f"{row['number']:03}.png"
                    _crop(im, row["box"]).save(target)
                    row["crop"] = str(target)
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows)


@contextmanager
def _prepared_report(root, batch, files, crops, originals):
    """Keep crops only if the full report and any submission snapshot succeed."""
    folder = None
    if crops or originals is not None:
        dest = inbox(root)
        if dest.is_symlink():
            raise ValueError("Feedback folder cannot be a symlink")
        dest.mkdir(exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix="crops-", dir=dest))
    try:
        yield report(root, batch, folder, originals, files)
    except BaseException:
        if folder:
            shutil.rmtree(folder, ignore_errors=True)
        raise


def _live(root, images):
    # Separate a rebuilt gallery from an earlier edition on the same URL.
    fingerprint = hashlib.sha256(
        json.dumps(images, sort_keys=True).encode()
    ).hexdigest()
    return inbox(root) / ("live-" + fingerprint + ".json")


def _latest(root, images):
    dest = inbox(root)
    if dest.is_symlink():
        raise ValueError("Feedback folder cannot be a symlink")
    live = _live(root, images)
    # Submitted snapshots are immutable copies of the matching live revision.
    # They must not replace the draft for a different image or reference.
    paths = (
        p
        for p in dest.glob("*.json")
        if p == live or not p.name.startswith(("live-", "submitted-"))
    )
    path = max(paths, key=lambda p: p.lstat().st_mtime_ns, default=None)
    if path and path.is_symlink():
        raise ValueError("Feedback file cannot be a symlink")
    return path


def _state(root, images):
    path = _latest(root, images)
    if path is None:
        return {"revision": "", "comments": []}
    raw = path.read_bytes()
    revision = hashlib.sha256(raw).hexdigest()
    try:
        rows = validate(json.loads(raw), images, allow_empty=True)["comments"]
    except ValueError:
        # An older manually submitted batch may refer to a different edition.
        if path == _live(root, images):
            raise
        rows = []
    return {"revision": revision, "comments": rows}


def server(root, port=0, once=False, *, crops=False, originals=None, **options):
    """Serve a snapshot of this page and its linked assets. No directory browsing."""
    html, files = _page(root, originals=originals, **options)
    lock = threading.Lock()
    images = _registry(html)
    assets = {
        p
        for p in images
        if p in files or p.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))
    }
    # Preserve intentional script and Blender download links, but not other files.
    for link in re.findall(r'<a\b[^>]*\bhref="([^"]+)"', html):
        if link.endswith((".py.txt", ".blend")):
            assets.add(unquote(link))
    meta = '<meta name="ctf-inbox" content="local">'
    meta += '<meta name="ctf-sync" content="auto">'
    session = secrets.token_hex(16) if once else ""
    if once:
        if "ctf-session" not in html:
            raise ValueError("Rebuild the page to use one-click submission")
        meta += f'<meta name="ctf-session" content="{session}">'
    body = html.replace(TAG, meta + TAG, 1).encode()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, data, mime="text/plain"):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self.reply(403, b"Forbidden")
            path = unquote(urlsplit(self.path).path)
            if path in ("/", "/index.html"):
                return self.reply(200, body, "text/html; charset=utf-8")
            if path[1:] in assets:
                try:
                    name = path[1:]
                    data = (
                        _checked_image(root, images[name], files=files)
                        if name in images
                        else _asset(root, name).read_bytes()
                    )
                    mime = mimetypes.guess_type(name)[0]
                    return self.reply(200, data, mime or "application/octet-stream")
                except (OSError, ValueError):
                    pass
            self.reply(404, b"Not found")

        def do_POST(self):
            if (
                self.path not in ("/feedback", "/feedback/state", "/feedback/sync")
                or self.headers.get("X-CTF-Session", "") != session
                or self.headers.get("Host") != host
                or self.headers.get("Origin") != "http://" + host
                or self.headers.get_content_type() != "application/json"
            ):
                return self.reply(403, b"Forbidden")
            try:
                size = int(self.headers.get("Content-Length", "-1"))
                if not 0 < size <= MAX_BYTES:
                    return self.reply(413, b"Invalid length")
                data = json.loads(self.rfile.read(size))
                with lock:
                    if httpd.batch is not None or httpd.expired:
                        return self.reply(410, b"Review closed")
                    if self.path == "/feedback/state":
                        state = _state(root, images)
                        return self.reply(
                            200, json.dumps(state).encode(), "application/json"
                        )
                    sync = self.path == "/feedback/sync"
                    if sync or once:
                        if not isinstance(data, dict):
                            return self.reply(400, b"Invalid feedback")
                        state = _state(root, images)
                        if data.get("revision") != state["revision"]:
                            return self.reply(409, b"Feedback changed in another tab")
                        if once and not sync:
                            # Deliver exactly the saved revision the user reviewed.
                            data = {"version": 1, "comments": state["comments"]}
                    batch = validate(data, images, allow_empty=sync)
                    _check_sources(
                        root, images, batch, files, None if sync else originals
                    )
                    if once and not sync:
                        # After 201 the command must not need to reopen any images.
                        with _prepared_report(
                            root, batch, files, crops, originals
                        ) as output:
                            path, revision = save(root, batch, submitted=True)
                        httpd.output = output
                        httpd.batch = batch
                    else:
                        path, revision = save(
                            root, batch, live=_live(root, images) if sync else None
                        )
            except (ValueError, RecursionError, OverflowError):
                return self.reply(400, b"Invalid or outdated feedback")
            except OSError:
                return self.reply(500, b"Could not save feedback")
            try:
                self.reply(
                    201,
                    json.dumps({"batch": path.name, "revision": revision}).encode(),
                    "application/json",
                )
            finally:
                if once and not sync:
                    httpd.shutdown()

        def log_message(self, *args):
            pass

    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    host = f"127.0.0.1:{httpd.server_port}"
    httpd.batch = None
    httpd.expired = False
    httpd.output = None

    def expire():
        with lock:
            if httpd.batch is not None:
                return
            httpd.expired = True
        httpd.shutdown()

    httpd.expire = expire
    return httpd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    build_page = actions.add_parser(
        "build", help="Make an offline page for a single image or a pair"
    )
    build_page.add_argument("image", type=Path)
    build_page.add_argument("out", type=Path)
    serve = actions.add_parser("serve", help="Open a local feedback inbox")
    serve.add_argument(
        "gallery", type=Path, help="Image file or generated gallery directory"
    )
    serve.add_argument("--port", type=int, default=0)
    serve.add_argument(
        "--once",
        action="store_true",
        help="Wait for Submit feedback, print that batch and exit",
    )
    serve.add_argument("--timeout", type=int, help="Limit --once to this many seconds")
    read = actions.add_parser(
        "read", help="Read the latest batch or an offline JSON export"
    )
    read.add_argument(
        "gallery", type=Path, help="Same image or gallery used with serve"
    )
    read.add_argument("--input", type=Path)
    for action in (serve, read):
        action.add_argument(
            "--crops", action="store_true", help="Save a preview crop for each comment"
        )
        action.add_argument(
            "--originals",
            type=Path,
            help="Crop full-resolution images from this rounds directory",
        )
    for action in (build_page, serve, read):
        pair = action.add_mutually_exclusive_group()
        pair.add_argument(
            "--reference", type=Path, help="Optional reference for a raw image"
        )
        pair.add_argument(
            "--previous",
            type=Path,
            help="Compare to an earlier render and mark the new image",
        )
    for action in (build_page, serve):
        action.add_argument("--lang", choices=("en", "zh-CN"), default="en")
        action.add_argument("--title", help="Page title for a raw image")
    args = parser.parse_args()
    try:
        if args.action == "build":
            build(
                args.image,
                args.out,
                reference=args.reference,
                previous=args.previous,
                lang=args.lang,
                title=args.title,
            )
            print(args.out / "index.html")
            return
        if args.gallery.is_symlink():
            raise ValueError("Image or gallery cannot be a symlink")
        root = args.gallery.resolve()
        dest = inbox(root)
        if dest.is_symlink():
            raise ValueError("Feedback folder cannot be a symlink")
        if args.action == "serve":
            if args.timeout is not None and args.timeout < 1:
                parser.error("--timeout must be positive")
            if not args.once and (args.timeout or args.crops or args.originals):
                parser.error(
                    "serve requires --once with --timeout, --crops or --originals"
                )
            with server(
                root,
                args.port,
                args.once,
                crops=args.crops,
                originals=args.originals,
                reference=args.reference,
                previous=args.previous,
                lang=args.lang,
                title=args.title,
            ) as httpd:
                print(f"http://127.0.0.1:{httpd.server_port}/", flush=True)
                timer = (
                    threading.Timer(args.timeout, httpd.expire)
                    if args.timeout
                    else None
                )
                if timer:
                    timer.start()
                try:
                    httpd.serve_forever()
                finally:
                    if timer:
                        timer.cancel()
                if httpd.expired:
                    parser.exit(
                        124, "Timed out without a submission. Drafts remain local.\n"
                    )
                if httpd.output is not None:
                    print(httpd.output, flush=True)
        else:
            html, files = _page(
                root,
                originals=args.originals,
                reference=args.reference,
                previous=args.previous,
            )
            images = _registry(html)
            path = args.input or _latest(root, images)
            if not path:
                parser.error("No feedback submitted for this gallery")
            batch = validate(
                json.loads(path.read_bytes()),
                images,
                allow_empty=not args.input and path == _live(root, images),
            )
            if not batch["comments"]:
                return
            _check_sources(root, images, batch, files, args.originals)
            with _prepared_report(
                root, batch, files, args.crops, args.originals
            ) as output:
                print(output, flush=True)
    except (OSError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
