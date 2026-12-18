"""Jalankan: python app/test_rules.py (tanpa pip install)."""
from copy import deepcopy
from datetime import date
from pathlib import Path
import tempfile
import unittest

try:
    from .rules import (allergy_matches, bpom_ok, effective_actives, is_safe,
                        load_products, recommend, rejection_reasons)
except ImportError:
    from rules import (allergy_matches, bpom_ok, effective_actives, is_safe,
                       load_products, recommend, rejection_reasons)

FIXTURES = Path(__file__).parent / "fixtures" / "products_test.csv"


def cv(acne=0, pig=0.0, skin="oily"):
    return {"quality": {"passed": True}, "mode": "simulation",
            "skin_type": {"label": skin, "confidence": 0.6},
            "acne": {"count": 5 if acne is not None else None, "level": acne},
            "pigmentation": {"area_pct": pig}}


class RuleTests(unittest.TestCase):
    def setUp(self):
        self.products = load_products(FIXTURES)

    def run_rules(self, result=None, answers=None, products=None):
        return recommend(result or cv(), answers or {},
                         self.products if products is None else products, allow_test_products=True)

    def test_01_pregnant_removes_retinoids_and_treatment(self):
        result = self.run_rules(cv(acne=1), {"pregnant": True})
        self.assertNotIn("treatment", result["routine"])
        self.assertTrue(any("Hamil" in msg for msg in result["messages"]))
        retinol_moist = {**self.products[4], "inci": "Aqua, Retinyl Palmitate"}
        self.assertFalse(is_safe(retinol_moist, {"pregnant": True}, "moisturizer", allow_test_products=True))

    def test_02_sensitive_excludes_perfume_and_denatured_alcohol(self):
        result = self.run_rules(cv(skin="dry"), {"sensitive": True})
        self.assertEqual(result["routine"]["moisturizer"]["id"], "test-moist")
        self.assertFalse(is_safe(self.products[5], {"sensitive": True}, "moisturizer", allow_test_products=True))

    def test_03_niacinamide_allergy_filters_every_slot_and_needs(self):
        result = self.run_rules(cv(acne=1), {"allergies": "niacinamide"})
        self.assertNotIn("niacinamide", result["needs"])
        for product in result["routine"].values():
            if product:
                self.assertNotIn("niacinamide", effective_actives(product))

    def test_04_high_acne_no_treatment_and_doctor_message(self):
        result = self.run_rules(cv(acne=3))
        self.assertNotIn("treatment", result["routine"])
        self.assertTrue(any("dokter" in msg for msg in result["messages"]))
        self.assertNotIn("salicylic_acid", result["needs"])

    def test_05_pigmentation_requests_sunscreen(self):
        result = self.run_rules(cv(pig=2.5))
        self.assertIsNotNone(result["routine"]["sunscreen"])
        self.assertTrue(any("Flek" in msg and "sunscreen" in msg for msg in result["messages"]))

    def test_06_unverified_product_never_selected(self):
        for condition in (cv(acne=1), cv(pig=3)):
            result = self.run_rules(condition)
            self.assertNotIn("test-unverified", [p["id"] for p in result["routine"].values() if p])

    def test_fixtures_rejected_without_explicit_test_mode(self):
        result = recommend(cv(), {}, self.products)
        self.assertTrue(all(product is None for product in result["routine"].values()))
        self.assertFalse(any(bpom_ok(p) for p in self.products))

    def test_questionnaire_overrides_model(self):
        self.assertEqual(self.run_rules(cv(skin="oily"), {"skin_type": "combination"})["skin_type"], "combination")

    def test_product_age_limit_filters_candidate(self):
        product = {**self.products[3], "min_age": "20"}
        self.assertFalse(is_safe(product, {"age": 18}, "treatment", allow_test_products=True))
        self.assertTrue(is_safe(product, {"age": 20}, "treatment", allow_test_products=True))

    def test_demo_rejects_nonadult_or_invalid_age(self):
        for age in [14, 101, True, "20"]:
            with self.assertRaises(ValueError):
                self.run_rules(answers={"age": age})

    def test_bpom_requires_evidence_not_only_number(self):
        product = {**self.products[0], "bpom": "NA18200107871", "bpom_status": "verified"}
        self.assertFalse(bpom_ok(product))
        product.update(bpom_source_url="https://cekbpom.pom.go.id/all-produk?query=NA18200107871",
                       bpom_checked_at=date.today().isoformat(), bpom_evidence="Snapshot lokal untuk tes",
                       bpom_registry_status="Berlaku", bpom_expires_at="2099-01-01",
                       inci_source_url="https://example.com/test-fixture-only")
        self.assertTrue(bpom_ok(product))
        product["bpom_source_url"] = "https://cekbpom.pom.go.id.evil.example/"
        self.assertFalse(bpom_ok(product))

    def test_expired_record_rejected_despite_berlaku_label(self):
        product = {**self.products[0], "bpom": "NA18200107871", "bpom_status": "verified",
                   "bpom_source_url": "https://cekbpom.pom.go.id/", "bpom_checked_at": date.today().isoformat(),
                   "bpom_evidence": "Fixture", "inci_source_url": "https://example.com/fixture",
                   "bpom_registry_status": "Berlaku", "bpom_expires_at": "2000-01-01"}
        self.assertFalse(bpom_ok(product))

    def test_bha_in_inci_not_assumed_to_be_salicylic_acid(self):
        self.assertNotIn("salicylic_acid", effective_actives({"inci": "Aqua, BHA", "actives": set()}))

    def test_fake_number_rejected_even_with_verified_status(self):
        self.assertFalse(bpom_ok({**self.products[0], "bpom_status": "verified"}))

    def test_breastfeeding_defers_treatment(self):
        self.assertNotIn("treatment", self.run_rules(cv(acne=2), {"breastfeeding": True})["routine"])

    def test_sensitive_allows_fatty_alcohol(self):
        product = {**self.products[4], "inci": "Aqua, Cetyl Alcohol, Cetearyl Alcohol, Glycerin"}
        self.assertTrue(is_safe(product, {"sensitive": True}, "moisturizer", allow_test_products=True))

    def test_alias_allergy_hyaluronic_and_perfume(self):
        self.assertTrue(allergy_matches(self.products[4], ["hyaluronic_acid"]))
        self.assertTrue(allergy_matches(self.products[5], ["fragrance"]))
        self.assertTrue(allergy_matches(self.products[5], ["pewangi"]))

    def test_untagged_retinal_in_inci_is_still_detected(self):
        product = {**self.products[3], "actives": set(), "inci": "Aqua, Retinal, Glycerin"}
        self.assertIn("retinol", effective_actives(product))
        self.assertFalse(is_safe(product, {"pregnant": True}, "treatment", allow_test_products=True))

    def test_bha_and_salicylic_are_one_family(self):
        product = {**self.products[1], "actives": {"bha", "salicylic_acid"}}
        self.assertTrue(is_safe(product, {}, "treatment", allow_test_products=True))
        self.assertFalse(is_safe({**product, "inci": "Aqua, Salicylic Acid, Glycolic Acid"}, {}, "treatment", allow_test_products=True))

    def test_skin_type_restriction_is_filter_for_treatment_too(self):
        product = {**self.products[1], "for_types": {"oily"}}
        reasons = rejection_reasons(product, {"skin_type": "dry"}, "treatment", allow_test_products=True)
        self.assertTrue(any("tipe kulit" in reason for reason in reasons))

    def test_missing_cv_is_unknown_and_not_zero(self):
        result = self.run_rules(cv(acne=None, pig=None))
        self.assertTrue(any("Jerawat belum" in msg for msg in result["messages"]))
        self.assertTrue(any("Flek belum" in msg for msg in result["messages"]))

    def test_invalid_cv_rejected(self):
        for condition in (cv(acne=4), cv(acne=True), cv(pig=-1), cv(pig=101), cv(pig=float("nan"))):
            with self.assertRaises(ValueError):
                self.run_rules(condition)

    def test_failed_photo_quality_stops_recommendation(self):
        condition = cv()
        condition["quality"] = {"passed": False}
        with self.assertRaises(ValueError):
            self.run_rules(condition)

    def test_no_product_reports_empty_slots(self):
        result = self.run_rules(products=[])
        self.assertEqual(set(result["routine"]), {"cleanser", "treatment", "moisturizer", "sunscreen"})
        self.assertTrue(all(p is None for p in result["routine"].values()))

    def test_does_not_modify_inputs_and_is_deterministic(self):
        before = deepcopy(self.products)
        self.assertEqual(self.run_rules(cv(acne=1)), self.run_rules(cv(acne=1)))
        self.assertEqual(self.products, before)

    def test_duplicate_id_rejected(self):
        text = FIXTURES.read_text(encoding="utf-8").splitlines()
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "bad.csv"
            target.write_text("\n".join(text + [text[1]]) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_products(target)

    def test_simulation_label_is_visible_in_result(self):
        result = self.run_rules()
        self.assertEqual(result["mode"], "simulation")
        self.assertTrue(any("produk uji fiktif" in msg for msg in result["messages"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
