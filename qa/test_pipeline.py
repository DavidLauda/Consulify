"""Pipeline contract tests with synthetic images; no trained model is claimed."""
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import pipeline
from pipeline_dummy import analyze as simulate


class PipelineTests(unittest.TestCase):
    def test_boundaries_follow_declared_project_cuts(self):
        self.assertEqual([pipeline.acne_level(n) for n in [0, 5, 6, 20, 21, 50, 51]], [0, 0, 1, 1, 2, 2, 3])

    def test_invalid_cuts_rejected(self):
        for cuts in ([5, 5, 20], [20, 5, 50], [5, 20], [-1, 5, 10]):
            with self.assertRaises(ValueError):
                pipeline.acne_level(5, cuts)

    def test_quality_is_not_face_detection(self):
        self.assertTrue(pipeline.quality_check(Image.new("RGB", (256, 256), (140, 140, 140)))[0])
        for image in [Image.new("RGB", (100, 100)), Image.new("RGB", (256, 256), "black"), Image.new("RGB", (256, 256), "white")]:
            self.assertFalse(pipeline.quality_check(image)[0])

    def test_simulation_explicit_and_partial_value_is_none(self):
        result = simulate(Image.new("RGB", (256, 256)), "Flek belum dianalisis")
        self.assertEqual(result["mode"], "simulation")
        self.assertIsNone(result["pigmentation"]["area_pct"])
        self.assertIsNone(result["quality"]["face_found"])

    def test_model_missing_does_not_fallback_to_simulation(self):
        with patch.object(pipeline, "_model", return_value=None):
            with self.assertRaises(FileNotFoundError):
                pipeline.analyze(Image.new("RGB", (256, 256), (140, 140, 140)))

    def test_simulated_missing_optional_models_are_unknown(self):
        result = simulate(Image.new("RGB", (256, 256)), "Model opsional belum tersedia")
        self.assertIsNone(result["skin_type"]["label"])
        self.assertIsNone(result["skin_type"]["confidence"])
        self.assertIsNone(result["pigmentation"]["area_pct"])

    def test_optional_missing_preserves_required_result_with_stubs(self):
        detection = MagicMock()
        detection.boxes = [object()] * 6
        with patch.object(pipeline, "_model", side_effect=[SimpleNamespace(task="detect"), None, None]), \
                patch.object(pipeline, "_predict", return_value=detection):
            result = pipeline.analyze(Image.new("RGB", (256, 256), (140, 140, 140)))
        self.assertEqual(result["mode"], "model")
        self.assertEqual(result["acne"], {"count": 6, "level": 1})
        self.assertIsNone(result["skin_type"]["label"])
        self.assertIsNone(result["pigmentation"]["area_pct"])

    def test_optional_failures_preserve_required_result_with_stubs(self):
        detection = MagicMock()
        detection.boxes = []
        with patch.object(pipeline, "_model", side_effect=[SimpleNamespace(task="detect"), RuntimeError("corrupt optional skin"), SimpleNamespace(task="detect")]), \
                patch.object(pipeline, "_predict", return_value=detection):
            result = pipeline.analyze(Image.new("RGB", (256, 256), (140, 140, 140)))
        self.assertEqual(result["acne"]["count"], 0)
        self.assertIsNone(result["skin_type"]["label"])
        self.assertIsNone(result["pigmentation"]["area_pct"])
        self.assertTrue(any("corrupt optional skin" in note for note in result["notes"]))
        self.assertTrue(any("segmentasi" in note for note in result["notes"]))

    def test_required_wrong_task_stops_instead_of_recommending(self):
        with patch.object(pipeline, "_model", return_value=SimpleNamespace(task="classify")):
            with self.assertRaisesRegex(ValueError, "harus model deteksi"):
                pipeline.analyze(Image.new("RGB", (256, 256), (140, 140, 140)))

    def test_library_failure_becomes_recoverable_error(self):
        model = MagicMock()
        model.predict.side_effect = Exception("library failure")
        with self.assertRaisesRegex(RuntimeError, "Inferensi jerawat gagal"):
            pipeline._predict(model, Image.new("RGB", (256, 256)), "jerawat")

    def test_overlapping_masks_count_union_only(self):
        left = [(0, 0), (4, 0), (4, 9), (0, 9)]
        classes = SimpleNamespace(tolist=lambda: [0, 0])
        result = SimpleNamespace(names={0: "pigmentation"}, masks=SimpleNamespace(xy=[left, left]), boxes=SimpleNamespace(cls=classes))
        self.assertEqual(pipeline.pigment_area_pct(result, (10, 10), ["pigmentation"]), 50.0)

    def test_class_mismatch_rejected(self):
        result = SimpleNamespace(names={0: "other"}, masks=None)
        with self.assertRaises(ValueError):
            pipeline.pigment_area_pct(result, (10, 10), ["pigmentation"])

    def test_no_predicted_masks_is_zero_after_valid_class(self):
        result = SimpleNamespace(names={0: "pigmentation"}, masks=None)
        self.assertEqual(pipeline.pigment_area_pct(result, (10, 10), ["pigmentation"]), 0.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
