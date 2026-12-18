"""Pengujian integrasi memakai katalog ASLI, bukan fixture fiktif."""
from datetime import date
import json
from pathlib import Path
import unittest

try:
    from .rules import bpom_ok, effective_actives, load_products, recommend
except ImportError:
    from rules import bpom_ok, effective_actives, load_products, recommend

ROOT = Path(__file__).resolve().parent.parent


def condition(level=1, pig=0.0):
    return {"mode": "simulation", "skin_type": {"label": "oily", "confidence": 0.55},
            "acne": {"count": None, "level": level}, "pigmentation": {"area_pct": pig}}


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.products = load_products()

    def test_real_entries_have_matching_evidence_or_are_held_for_review(self):
        self.assertEqual(len({p["bpom"] for p in self.products}), len(self.products))
        for product in self.products:
            with self.subTest(product=product["name"]):
                if product["bpom_status"] == "review_required":
                    self.assertFalse(bpom_ok(product))
                    continue
                self.assertTrue(bpom_ok(product))
                evidence = json.loads((ROOT / product["bpom_evidence"]).read_text(encoding="utf-8"))
                registration = evidence["registration"]
                self.assertEqual(registration["PRODUCT_REGISTER"], product["bpom"])
                self.assertEqual(registration["PRODUCT_NAME"], product["bpom_registered_name"])
                self.assertEqual(registration["PRODUCT_BRANDS"], product["bpom_registered_brand"])
                self.assertEqual(registration["STATUS"], "Berlaku")
                self.assertGreaterEqual(registration["PRODUCT_EXPIRED"], date.today().isoformat())
                self.assertEqual(evidence["manufacturer_inci"], product["inci"])
                self.assertNotIn("CONTOH", product["name"])

    def test_ordinary_case_has_four_real_products(self):
        result = recommend(condition(), {}, self.products)
        self.assertTrue(all(p is not None for p in result["routine"].values()))
        self.assertEqual(len(result["routine"]), 4)

    def test_pregnant_has_basics_and_no_treatment(self):
        result = recommend(condition(), {"pregnant": True}, self.products)
        self.assertEqual(set(result["routine"]), {"cleanser", "moisturizer", "sunscreen"})
        self.assertTrue(all(p is not None for p in result["routine"].values()))

    def test_sensitive_has_no_perfume_or_denat(self):
        result = recommend(condition(), {"sensitive": True}, self.products)
        for p in result["routine"].values():
            if p:
                self.assertFalse(effective_actives(p) & {"fragrance", "alcohol_denat"})

    def test_niacinamide_allergy_selects_alternative_cleanser(self):
        result = recommend(condition(), {"allergies": ["niacinamide"]}, self.products)
        self.assertIn("Sensatia", result["routine"]["cleanser"]["name"])
        for p in result["routine"].values():
            if p:
                self.assertNotIn("niacinamide", effective_actives(p))

    def test_high_level_removes_treatment(self):
        result = recommend(condition(level=3), {}, self.products)
        self.assertNotIn("treatment", result["routine"])
        self.assertTrue(any("dokter" in m for m in result["messages"]))

    def test_high_pigmentation_has_sunscreen(self):
        result = recommend(condition(pig=2.5), {}, self.products)
        self.assertIsNotNone(result["routine"]["sunscreen"])
        self.assertTrue(any("Flek" in m for m in result["messages"]))

    def test_allergy_without_alternative_does_not_force_product(self):
        result = recommend(condition(), {"allergies": ["aqua", "water"]}, self.products)
        self.assertIsNone(result["routine"]["sunscreen"])
        self.assertTrue(any("sunscreen" in m for m in result["messages"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
