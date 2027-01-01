# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Validate the key=value CLI before building a potentially expensive scene."""

import math
import sys

DEFAULTS = {"clay": (960, 16), "look": (1100, 40), "final": (1920, 160)}
OPTIONS = {
    "cam",
    "stage",
    "w",
    "spp",
    "ev",
    "gpu",
    "note",
    "note_alt",
    "blend",
    "lang",
    "raw",
    "review",
}


class OptionError(ValueError):
    """A CLI or scene option that cannot be used for this render."""


def parse_options(args):
    options = {}
    for arg in args:
        key, separator, value = arg.partition("=")
        if not separator or key not in OPTIONS or (not value and key != "note"):
            raise OptionError(
                f"Invalid option {arg!r}. Expected {', '.join(sorted(OPTIONS))} as key=value"
            )
        if key in options:
            raise OptionError(f"Duplicate option: {key}")
        options[key] = value
    if options.get("lang", "en") not in ("en", "zh-CN"):
        raise OptionError("lang must be en or zh-CN")
    if "note_alt" in options and not (
        options["note_alt"].strip() and options.get("note", "").strip()
    ):
        raise OptionError("note_alt requires a non-empty note and translation")
    if options.get("raw", "latest") not in ("latest", "keep"):
        raise OptionError("raw must be latest or keep")
    stage = options.setdefault("stage", "clay")
    if stage not in DEFAULTS:
        raise OptionError(f"Unknown stage {stage!r}. Choose from {', '.join(DEFAULTS)}")
    if "review" in options:
        if stage != "final":
            raise OptionError("review requires stage=final")
        if options["review"] not in ("self", "high"):
            raise OptionError("review must be self or high")
    for key, default in zip(("w", "spp"), DEFAULTS[stage]):
        try:
            value = int(options.get(key, default))
            if value < 1:
                raise ValueError
        except ValueError:
            raise OptionError(f"{key} must be a positive integer") from None
        options[key] = value
    if "ev" in options:
        try:
            options["ev"] = float(options["ev"])
            if not math.isfinite(options["ev"]):
                raise ValueError
        except ValueError:
            raise OptionError("ev must be a finite number") from None
    return options


def camera_settings(scene, options):
    if not callable(getattr(scene, "build", None)):
        raise OptionError("Scene must define build()")
    if not getattr(scene, "CAMS", None):
        raise OptionError("Scene must define at least one camera in CAMS")
    camera = options.get("cam", next(iter(scene.CAMS)))
    if camera not in scene.CAMS or any(char in camera for char in "/\\\0"):
        raise OptionError(
            f"Invalid camera {camera!r}. Choose from {', '.join(scene.CAMS)}"
        )
    required = getattr(scene, "MUST_SEE", ())
    if isinstance(required, dict):
        required = required.get(camera, required.get("*", ()))
    return camera, required


def configure_device(cycles, preferences, gpu):
    if gpu and gpu.lower() == "auto":
        backend = {"darwin": "metal", "linux": "optix"}.get(sys.platform)
        if backend:
            try:
                return configure_device(cycles, preferences, backend)
            except (OptionError, RuntimeError) as exc:
                print(f"gpu=auto ({backend}): {exc}. Using CPU.", file=sys.stderr)
        gpu = None
    if gpu is None:
        cycles.device = "CPU"
        devices = preferences.get_devices_for_type("CPU")
        return "CPU", [device.name for device in devices if device.type == "CPU"] or [
            "CPU"
        ]

    backend = gpu.upper()
    try:
        if backend == "NONE":
            raise ValueError
        preferences.compute_device_type = backend
    except (ValueError, TypeError):
        raise OptionError(
            f"Unsupported Cycles backend gpu={gpu}. Omit gpu for CPU"
        ) from None

    # Preferences may also contain stale entries for disconnected devices.
    available = preferences.get_devices_for_type(backend)
    selected = {
        device.id: device.name
        for device in available
        if device.type == backend and device.meets_driver_requirement
    }
    if not selected:
        raise OptionError(f"No usable {backend} device found. Omit gpu for CPU")
    for device in preferences.devices:
        device.use = device.type == backend and device.id in selected
    cycles.device = "GPU"
    return backend, list(selected.values())
