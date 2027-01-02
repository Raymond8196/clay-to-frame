# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Prepare this skill checkout and verify it with a small Blender render."""

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PYTHON = ENV / "bin/python"
REQUIRED = (
    "run.py",
    "page.py",
    "feedback.py",
    "review.py",
    "requirements.txt",
    "kit/options.py",
    "kit/lessons.py",
    "kit/gallery.html",
    "kit/feedback.html",
    "kit/feedback.js",
    "kit/review.html",
    "scenes/template.py",
    "scenes/rf.py",
    "references/workflow.en.md",
    "references/workflow.zh-CN.md",
    "references/pitfalls.md",
    "references/pitfalls.en.md",
    "references/by-type.md",
    "references/by-type.en.md",
)
LINUX_LIBS = (
    "libgl1 libegl1 libxkbcommon0 libsm6 libxrender1 libxi6 libxxf86vm1 "
    "libxfixes3 libxinerama1 libxrandr2 libwayland-client0"
)


def run(*args, cwd=None, capture=False):
    result = subprocess.run(
        args,
        cwd=cwd or ROOT,
        check=True,
        text=True,
        stdout=subprocess.PIPE if capture else None,
    )
    return result.stdout.strip() if capture else None


def prepare_checkout(root):
    """Some skill installers copy a Git checkout containing only root files."""
    if not (root / "kit").exists() and (root / ".git").is_dir():
        # Never replace a user's custom sparse selection or repair by switching refs.
        if (
            Path(
                run("git", "rev-parse", "--show-toplevel", cwd=root, capture=True)
            ).resolve()
            != root.resolve()
        ):
            raise RuntimeError("Refusing to modify an unrelated checkout.")
        selection = subprocess.run(
            ["git", "sparse-checkout", "list"],
            check=False,
            cwd=root,
            capture_output=True,
            text=True,
        )
        if selection.returncode == 0 and not selection.stdout.strip():
            run(
                "git",
                "sparse-checkout",
                "set",
                "--no-cone",
                "/*",
                "!/*/",
                "/kit/",
                "/scenes/",
                "/references/",
                "/docs/**/*.md",
                "/tools/rf_views.py",
                "/tools/check_passes.py",
                cwd=root,
            )
    missing = [name for name in REQUIRED if not (root / name).is_file()]
    if missing:
        raise RuntimeError(
            f"Missing {', '.join(missing)}. Install the repository in a new folder "
            "with git clone --depth 1 --filter=blob:none --sparse, then run install.py."
        )


def prepare_python():
    uv = shutil.which("uv")
    if ENV.is_symlink() or (ENV.exists() and not (ENV / "pyvenv.cfg").is_file()):
        raise RuntimeError(f"Cannot safely use {ENV}. Choose a fresh checkout.")
    if not ENV.exists():
        if uv:
            run(uv, "venv", "--python", "3.13", ENV)
        else:
            python = (
                sys.executable
                if sys.version_info[:2] == (3, 13)
                else shutil.which("python3.13")
            )
            if not python:
                raise RuntimeError(
                    "Install uv or CPython 3.13 with venv, then rerun install.py."
                )
            run(python, "-m", "venv", ENV)
    if (
        not PYTHON.is_file()
        or run(
            PYTHON,
            "-I",
            "-c",
            "import sys; print(sys.implementation.name, *sys.version_info[:2], sys.prefix != sys.base_prefix)",
            capture=True,
        )
        != "cpython 3 13 True"
    ):
        raise RuntimeError(
            f"Expected a CPython 3.13 virtual environment at {ENV}. Choose a fresh checkout."
        )
    if uv:
        run(uv, "pip", "install", "--python", PYTHON, "-r", "requirements.txt")
        run(uv, "pip", "check", "--python", PYTHON)
    else:
        run(
            PYTHON,
            "-Im",
            "pip",
            "--disable-pip-version-check",
            "install",
            "-r",
            "requirements.txt",
        )
        run(PYTHON, "-Im", "pip", "check")


def fingerprint():
    digest = hashlib.sha256()
    for path in [
        ROOT / "install.py",
        *(ROOT / name for name in REQUIRED),
        *sorted((ROOT / "kit").rglob("*.py")),
    ]:
        digest.update(path.read_bytes())
    digest.update(str(PYTHON.resolve()).encode())
    return digest.hexdigest()


def smoke_test(lang):
    # A throwaway project exercises cross-project imports and keeps test rounds
    # out of the user's journal. Retain only a small preview in the environment.
    with TemporaryDirectory(prefix="clay-to-frame-") as folder:
        project = Path(folder)
        scene = project / "mug.py"
        shutil.copyfile(ROOT / "scenes/template.py", scene)
        run(
            PYTHON,
            ROOT / "run.py",
            scene,
            "stage=look",
            "w=160",
            "spp=2",
            "gpu=auto",
            f"lang={lang}",
            cwd=project,
        )
        run(
            PYTHON,
            ROOT / "page.py",
            "rounds",
            "journal",
            "--lang",
            lang,
            "--require-translations",
            cwd=project,
        )
        archive = project / "rounds/mug"
        (record,) = json.loads((archive / "rounds.json").read_text(encoding="utf-8"))
        png = archive / record["file"]
        run(
            PYTHON,
            "-I",
            "-c",
            "import sys; from PIL import Image; im = Image.open(sys.argv[1]); "
            "lo, hi = im.convert('L').getextrema(); "
            "sys.exit(0 if im.size == (160, 90) and hi > lo else 'Invalid test image')",
            png,
        )
        if not (project / "journal/index.html").is_file():
            raise RuntimeError("Missing journal/index.html")
        shutil.copyfile(png, ENV / "clay-to-frame.png")
        return f"Blender {record['blender_version']} · {record['backend']} · {', '.join(record['devices'])}"


def setup(lang, recheck):
    prepare_checkout(ROOT)
    prepare_python()
    key = fingerprint()
    marker = ENV / "clay-to-frame.txt"
    if not recheck and marker.is_file() and (ENV / "clay-to-frame.png").is_file():
        previous, _, device = marker.read_text(encoding="utf-8").partition("\n")
        if previous == key and device:
            print(
                "上次自检通过" if lang == "zh-CN" else "Previous check passed", device
            )
            return
    marker.unlink(missing_ok=True)
    device = smoke_test(lang)
    marker.write_text(f"{key}\n{device}", encoding="utf-8")
    print("自检通过" if lang == "zh-CN" else "Self-test passed", device)
    print(ENV / "clay-to-frame.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("en", "zh-CN"), default="en")
    parser.add_argument("--recheck", action="store_true", help="Repeat the test render")
    args = parser.parse_args()
    try:
        setup(args.lang, args.recheck)
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        zh = args.lang == "zh-CN"
        print("安装失败" if zh else "Setup failed", exc, file=sys.stderr)
        if sys.platform == "linux" and isinstance(exc, subprocess.CalledProcessError):
            print(
                "若缺少系统动态库，请检查 Ubuntu 软件包"
                if zh
                else "For missing shared libraries on Ubuntu, check",
                LINUX_LIBS,
                file=sys.stderr,
            )
        return 1
    print("渲染解释器" if args.lang == "zh-CN" else "Render with", PYTHON)
    return 0


if __name__ == "__main__":
    sys.exit(main())
