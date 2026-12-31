# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

import unittest
from types import SimpleNamespace

from kit.options import camera_settings, configure_device, parse_options


class OptionsTests(unittest.TestCase):
    def test_defaults_and_overrides(self):
        self.assertEqual(parse_options([]), {"stage": "clay", "w": 960, "spp": 16})
        self.assertEqual(
            parse_options(["stage=final", "ev=-0.25", "note=a=b", "spp=4"]),
            {"stage": "final", "ev": -0.25, "note": "a=b", "w": 1920, "spp": 4},
        )

    def test_reject_invalid_options(self):
        for argument in (
            "stage=test",
            "lang=abc",
            "note_alt=translation without original",
            "raw=yes",
            "camera=front",
            "cam=",
            "w=-8",
            "spp=0",
            "spp=2.5",
            "ev=nan",
            "ev=inf",
            "w",
        ):
            with self.subTest(argument=argument), self.assertRaises(ValueError):
                parse_options([argument])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            parse_options(["w=100", "w=200"])

    def test_per_camera_requirements_and_legacy_sequences(self):
        scene = SimpleNamespace(
            CAMS={"hero": {}, "macro": {}}, build=lambda: None, MUST_SEE=("A",)
        )
        self.assertEqual(camera_settings(scene, {"cam": "macro"}), ("macro", ("A",)))
        scene.MUST_SEE = {"hero": ("A", "B")}
        self.assertEqual(camera_settings(scene, {}), ("hero", ("A", "B")))
        self.assertEqual(camera_settings(scene, {"cam": "macro"}), ("macro", ()))
        scene.MUST_SEE["*"] = ("C",)
        self.assertEqual(camera_settings(scene, {"cam": "macro"}), ("macro", ("C",)))
        with self.assertRaisesRegex(ValueError, "Invalid camera"):
            camera_settings(scene, {"cam": "typo"})

    def test_select_only_present_compatible_devices(self):
        def device(name, backend, compatible=True):
            return SimpleNamespace(
                id=name,
                name=name,
                type=backend,
                meets_driver_requirement=compatible,
                use=True,
            )

        devices = [
            device("CPU", "CPU"),
            device("other", "CUDA"),
            device("current", "OPTIX"),
            device("old driver", "OPTIX", False),
            device("disconnected", "OPTIX"),
        ]
        preferences = SimpleNamespace(
            devices=devices, get_devices_for_type=lambda kind: devices[:-1]
        )
        cycles = SimpleNamespace()
        self.assertEqual(
            configure_device(cycles, preferences, "optix"), ("OPTIX", ["current"])
        )
        self.assertEqual(cycles.device, "GPU")
        self.assertEqual([d.use for d in devices], [False, False, True, False, False])
        with self.assertRaisesRegex(ValueError, "No usable METAL"):
            configure_device(cycles, preferences, "metal")
        self.assertEqual(configure_device(cycles, preferences, None), ("CPU", ["CPU"]))
        self.assertEqual(cycles.device, "CPU")
