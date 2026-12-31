# SPDX-FileCopyrightText: 2026 Raymond8196
# SPDX-License-Identifier: GPL-3.0-or-later

"""Fast geometry and visibility checks, without invoking the renderer."""

import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import bpy
import numpy as np

from kit import geo, lint, rig
from scenes import cafe, lemons, rain, rf


class BlenderTests(unittest.TestCase):
    def setUp(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)

    def assert_outward(self, obj):
        import bmesh

        mesh = bmesh.new()
        try:
            mesh.from_mesh(obj.data)
            self.assertTrue(
                all(edge.is_manifold and edge.is_contiguous for edge in mesh.edges)
            )
            self.assertGreater(mesh.calc_volume(signed=True), 0, obj.name)
        finally:
            mesh.free()

    def test_extrude_winding_and_bevel(self):
        square = [(0, 0), (1, 0), (1, 1), (0, 1)]
        for order in (1, -1):
            for height in (1, -1):
                for bevel in (0, 0.03):
                    with self.subTest(order=order, height=height, bevel=bevel):
                        obj = geo.extrude("unit", square[::order], height, None, bevel)
                        self.assert_outward(obj)
                        for face in obj.data.polygons:
                            if abs(face.normal.z) > 0.99:
                                self.assertGreater(
                                    (face.center.z - height / 2) * face.normal.z, 0
                                )

    def test_size_names_do_not_capture_unrelated_meshes(self):
        geo.rbox("pan", (0.26, 0.26, 0.04), None, 0)
        geo.put(geo.rbox("panel", (1, 0.05, 1), None, 0), (0, 1, 0))
        bpy.context.view_layer.update()

        def sizes(key, expected):
            return [w for w in lint.run({key: expected}) if w[0] == "size"]

        self.assertEqual(sizes("pan", (0.26, 0.26, 0.04)), [])
        self.assertIn("is ", sizes("pan", (0.5, 0.5, 0.04))[0][2])
        self.assertIn("is ", sizes("pan*", (0.26, 0.26, 0.04))[0][2])
        bpy.data.objects.remove(bpy.data.objects["pan"], do_unlink=True)
        self.assertEqual(sizes("pan", (1, 0.05, 1))[0][2], "object not found")

    def test_size_checks_still_measure_group_extents(self):
        geo.rbox("body_top", (1, 1, 1), None, 0)
        geo.put(geo.rbox("body_bottom", (1, 1, 1), None, 0), (0, 0, -1))
        bpy.context.view_layer.update()
        self.assertFalse([w for w in lint.run({"body": (1, 1, 2)}) if w[0] == "size"])
        self.assertTrue([w for w in lint.run({"body": (1, 1, 1)}) if w[0] == "size"])

    def test_rf_shells(self):
        rf.housing(None, None, None, None, None, None)
        for name in ("base", "trim", "wrap", "ledge", "top"):
            self.assert_outward(bpy.data.objects[name])

    def test_shared_props(self):
        self.assertIs(cafe.coffee, rain.coffee)
        self.assertIs(cafe.book, rain.book)

    def test_hidden_targets_and_occluders(self):
        rig.camera(loc=(0, -2, 0), target=(0, 0, 0), lens=36)
        target = geo.rbox("target", (0.2,) * 3, None, 0)
        bpy.context.view_layer.update()
        baseline = lint.visible("target")
        self.assertGreater(baseline, 0.12)
        for attribute, hidden in (("hide_render", True), ("visible_camera", False)):
            setattr(target, attribute, hidden)
            bpy.context.view_layer.update()
            self.assertEqual(lint.visible("target"), 0)
            setattr(target, attribute, not hidden)
        cover = geo.put(geo.rbox("cover", (0.6,) * 3, None, 0), (0, -1, 0))
        bpy.context.view_layer.update()
        self.assertEqual(lint.visible("target"), 0)
        for attribute, hidden in (("hide_render", True), ("visible_camera", False)):
            setattr(cover, attribute, hidden)
            bpy.context.view_layer.update()
            self.assertEqual(lint.visible("target"), baseline)
            setattr(cover, attribute, not hidden)
        collection = bpy.data.collections.new("hidden")
        bpy.context.scene.collection.children.link(collection)
        collection.objects.link(cover)
        bpy.context.scene.collection.objects.unlink(cover)
        collection.hide_render = True
        bpy.context.view_layer.update()
        self.assertEqual(lint.visible("target"), baseline)
        self.assertEqual(lint.visible("cover"), 0)
        collection.hide_render = False
        cover.name = "_glass"
        bpy.context.view_layer.update()
        self.assertEqual(lint.visible("target"), baseline)

    def test_visible_closeup_with_corners_outside_frame(self):
        rig.camera(loc=(0, -1, 0), target=(0, 0, 0), lens=80)
        geo.mesh(
            "panel", [(-2, 0, -2), (2, 0, -2), (2, 0, 2), (-2, 0, 2)], [[0, 1, 2, 3]]
        )
        bpy.context.view_layer.update()
        self.assertLess(lint.visible("panel"), 0.12)
        warnings = lint.run(must_see=["panel"])
        self.assertNotIn("hidden", [w[0] for w in warnings])

    def test_missing_and_empty_meshes(self):
        geo.link(bpy.data.objects.new("empty", bpy.data.meshes.new("empty")))
        rig.camera(loc=(0, -2, 0), target=(0, 0, 0))
        bpy.context.view_layer.update()
        self.assertIsNone(lint.visible("missing"))
        self.assertEqual(lint.visible("empty"), 0)
        warnings = lint.run(must_see=["missing", "empty"], contact={"empty": 0})
        self.assertEqual(
            [(w[0], w[1]) for w in warnings],
            [("contact", "empty"), ("hidden", "missing"), ("hidden", "empty")],
        )

    def test_cache_keys_include_shape_precision_and_parameters(self):
        calls = []

        def simulate():
            calls.append(1)
            return np.array([len(calls)])

        with (
            TemporaryDirectory() as tmp,
            patch.object(sys, "argv", ["run.py", str(Path(tmp) / "scene.py")]),
        ):
            data = np.array([1.0, 2.0])
            for value, mass, result in (
                (data, 0.2, 1),
                (data, 0.2, 1),
                (data.reshape(2, 1), 0.2, 2),
                (data, 0.2 + 1e-10, 3),
                (data.astype(np.float32), 0.2, 4),
            ):
                self.assertEqual(
                    geo.cached("cloth", simulate, value, mass).item(), result
                )

    def test_cloth_cache_tracks_solver_parameters(self):
        with (
            TemporaryDirectory() as tmp,
            patch.object(sys, "argv", ["run.py", str(Path(tmp) / "scene.py")]),
        ):
            cache = Path(tmp) / "cache"
            for frames, mass, count in [
                (2, 0.2, 1),
                (2, 0.2, 1),
                (2, 0.3, 2),
                (3, 0.3, 3),
            ]:
                bpy.ops.wm.read_factory_settings(use_empty=True)
                sc = bpy.context.scene
                original = (sc.frame_start, sc.frame_end, sc.frame_current)
                lemons.napkin(12, 10, frames=frames, mass=mass)
                self.assertEqual(len(list(cache.glob("napkin_*.npy"))), count)
                self.assertEqual(
                    (sc.frame_start, sc.frame_end, sc.frame_current), original
                )
                self.assertEqual(list(bpy.data.meshes.keys()), ["napkin"])
