"""Profil kulit + hasil CV -> kandidat bahan + rutinitas yang lolos filter MVP.

Pure Python, tanpa GPU/dependensi eksternal. Baca ../RULES_AND_SOURCES.md.
Lolos filter bukan jaminan keamanan medis, efektivitas, atau keaslian produk.
"""
from __future__ import annotations

import csv
from datetime import date
import math
from pathlib import Path
import re
from urllib.parse import urlparse

PIG_THRESHOLD = 1.0  # persen seluruh gambar; asumsi proyek, bukan ambang klinis
SLOTS = ("cleanser", "treatment", "moisturizer", "sunscreen")
SKIN_NEEDS = {
    "oily": ["niacinamide"],
    "dry": ["hyaluronic_acid", "ceramide"],
    "normal": ["hyaluronic_acid"],
    "combination": ["niacinamide", "hyaluronic_acid"],
}
ACNE_NEEDS = {
    1: ["salicylic_acid", "niacinamide"],
    2: ["salicylic_acid", "benzoyl_peroxide", "niacinamide"],
}
PIG_NEEDS = ["niacinamide", "vitamin_c"]
HARSH = {"retinol", "salicylic_acid", "benzoyl_peroxide", "aha", "pha"}
PREGNANCY_AVOID = {"retinol", "hydroquinone"}
ALIASES = {
    "niacinamide": {"niacinamide", "nicotinamide"},
    "hyaluronic_acid": {"hyaluronic acid", "sodium hyaluronate", "hydrolyzed hyaluronic acid",
                        "sodium acetylated hyaluronate", "hydrolyzed sodium hyaluronate",
                        "sodium hyaluronate crosspolymer", "potassium hyaluronate"},
    "ceramide": {"ceramide", "ceramide np", "ceramide ap", "ceramide eop", "ceramide ns",
                 "ceramide as", "ceramide ng", "ceramide eos"},
    "salicylic_acid": {"salicylic acid", "bha", "betaine salicylate", "capryloyl salicylic acid"},
    "benzoyl_peroxide": {"benzoyl peroxide"},
    "vitamin_c": {"ascorbic acid", "3 o ethyl ascorbic acid", "ethyl ascorbic acid",
                  "ascorbyl glucoside", "sodium ascorbyl phosphate", "magnesium ascorbyl phosphate",
                  "ascorbyl tetraisopalmitate", "tetrahexyldecyl ascorbate"},
    "retinol": {"retinol", "retinal", "retinaldehyde", "retinoid", "retinoids", "retinyl palmitate",
                "retinyl acetate", "retinyl propionate", "hydroxypinacolone retinoate",
                "tretinoin", "isotretinoin", "adapalene", "tazarotene", "trifarotene"},
    "hydroquinone": {"hydroquinone"},
    "aha": {"aha", "glycolic acid", "lactic acid", "mandelic acid"},
    "pha": {"pha", "gluconolactone", "lactobionic acid"},
    "fragrance": {"parfum", "fragrance", "perfume", "pewangi", "aroma"},
    "alcohol_denat": {"alcohol denat", "alcohol denatured", "denatured alcohol", "sd alcohol 40 b"},
}
ACTIVE_KEYS = set(ALIASES) - {"fragrance", "alcohol_denat"}
DEFAULT_PRODUCTS = Path(__file__).with_name("products.csv")
REQUIRED_COLUMNS = {"id", "name", "category", "bpom", "actives", "inci", "for_types"}


def normalize(value):
    """Case insensitive; tanda pemisah ejaan umum disamakan."""
    return re.sub(r"\s+", " ", re.sub(r"[_\-–]", " ", str(value).casefold())).strip(" .")


def _family(value):
    value = normalize(value)
    for family, aliases in ALIASES.items():
        if value == normalize(family) or value in aliases:
            return family
    return value.replace(" ", "_")


def _split(value):
    if isinstance(value, (set, list, tuple)):
        return {str(x).strip() for x in value if str(x).strip()}
    return {x.strip() for x in str(value or "").split(";") if x.strip()}


def ingredient_tokens(product):
    # INCI bisa dipisahkan koma atau titik koma. Daftar harus lengkap dari sumbernya.
    return {normalize(x) for x in re.split(r"[,;\n]", product.get("inci", "")) if normalize(x)}


def _contains(token, term):
    """Word boundary: 'alcohol' tidak mencocokkan 'alcoholic'."""
    return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", token) is not None


def effective_actives(product):
    # Periksa INCI juga: tag yang terlewat tidak boleh melewatkan retinol/pewangi.
    tags = {_family(x) for x in _split(product.get("actives", set()))}
    tokens = ingredient_tokens(product)
    for family, aliases in ALIASES.items():
        # BHA dalam INCI bisa berarti antioxidant butylated hydroxyanisole,
        # bukan otomatis beta-hydroxy acid. Singkatan kelompok hanya untuk tag.
        inci_aliases = aliases - {"bha", "aha", "pha"}
        if any(_contains(token, alias) for token in tokens for alias in inci_aliases):
            tags.add(family)
    return tags


def _allergy_terms(value):
    if isinstance(value, str):
        return [x.strip() for x in re.split(r"[,;]", value) if x.strip()]
    return [str(x).strip() for x in (value or []) if str(x).strip()]


def allergy_matches(product, allergies):
    tokens = ingredient_tokens(product)
    tags = effective_actives(product)
    matches = []
    for allergy in _allergy_terms(allergies):
        family = _family(allergy)
        terms = ALIASES.get(family, {normalize(allergy)}) | {normalize(allergy)}
        if family in tags or any(_contains(token, term) for token in tokens for term in terms):
            matches.append(allergy)
    return matches


def load_products(path=DEFAULT_PRODUCTS):
    """Path default relatif file ini sehingga bisa dipanggil dari folder mana pun."""
    rows = []
    seen = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Kolom katalog belum lengkap: {', '.join(sorted(missing))}")
        for line, raw in enumerate(reader, start=2):
            if None in raw or any(raw.get(key) is None for key in REQUIRED_COLUMNS):
                raise ValueError(f"Baris CSV {line} memiliki jumlah kolom yang salah.")
            row = {key: (value or "").strip() for key, value in raw.items()}
            if not row["id"] or row["id"] in seen:
                raise ValueError(f"ID kosong/duplikat di baris {line}.")
            if not row["name"] or row["category"] not in SLOTS:
                raise ValueError(f"Nama/kategori produk tidak valid di baris {line}.")
            row["actives"] = {_family(x) for x in _split(row["actives"])}
            if row["actives"] - ACTIVE_KEYS:
                raise ValueError(f"Tag bahan tidak dikenal di baris {line}: {row['actives'] - ACTIVE_KEYS}")
            row["for_types"] = {x.casefold() for x in _split(row["for_types"])}
            if not row["for_types"] or row["for_types"] - (set(SKIN_NEEDS) | {"all"}):
                raise ValueError(f"for_types tidak valid di baris {line}.")
            seen.add(row["id"])
            rows.append(row)
    return rows


def _official_bpom_url(url):
    parsed = urlparse(url)
    return (parsed.scheme == "https" and parsed.hostname in
            {"cekbpom.pom.go.id", "www.cekbpom.pom.go.id"})


def _date_checked(value):
    try:
        return date.fromisoformat(value) <= date.today()
    except (ValueError, TypeError):
        return False


def _not_expired(value):
    try:
        return date.fromisoformat(value) >= date.today()
    except (ValueError, TypeError):
        return False


def bpom_ok(product):
    """Validasi metadata pemeriksaan; bukan pencarian BPOM online saat runtime."""
    number = re.sub(r"\s", "", product.get("bpom", "")).upper()
    return bool(
        re.fullmatch(r"N[A-E]\d{11}", number)
        and product.get("bpom_status") == "verified"
        and _official_bpom_url(product.get("bpom_source_url", ""))
        and _date_checked(product.get("bpom_checked_at", ""))
        and product.get("bpom_registry_status") == "Berlaku"
        and _not_expired(product.get("bpom_expires_at", ""))
        and product.get("bpom_evidence", "").strip()
        and product.get("inci", "").strip()
        and product.get("inci_source_url", "").startswith("https://")
    )


def rejection_reasons(product, answers, slot, *, allow_test_products=False):
    """Daftar alasan produk disisihkan; bisa ditampilkan sebagai audit keputusan."""
    reasons = []
    fixture = product.get("bpom_status") == "test_fixture"
    if not (allow_test_products and fixture) and not bpom_ok(product):
        reasons.append("BPOM/INCI belum memiliki bukti pemeriksaan yang lengkap")
    if not product.get("inci", "").strip():
        reasons.append("Daftar INCI kosong")
    if product.get("category") != slot:
        reasons.append("Kategori tidak sesuai slot")
    age = answers.get("age")
    if age is not None and age < int(product.get("min_age", 0) or 0):
        reasons.append("Belum memenuhi batas usia pada metadata produk")
    skin = answers.get("skin_type")
    for_types = {x.casefold() for x in _split(product.get("for_types", set()))}
    if skin and skin not in for_types and "all" not in for_types:
        reasons.append("Tidak ditag untuk tipe kulit ini")
    tags = effective_actives(product)
    harsh = tags & HARSH
    if len(harsh) >= 2:
        reasons.append("Lebih dari satu kelompok aktif iritatif; dibatasi oleh kebijakan MVP")
    if slot != "treatment" and harsh:
        reasons.append("Aktif iritatif dibatasi ke slot treatment pada MVP")
    if answers.get("pregnant") or answers.get("breastfeeding"):
        if tags & PREGNANCY_AVOID:
            reasons.append("Mengandung retinoid/hydroquinone")
        if slot == "treatment":
            reasons.append("Treatment ditunda selama hamil/menyusui pada MVP")
    if answers.get("sensitive"):
        if tags & {"fragrance", "alcohol_denat"}:
            reasons.append("Mengandung pewangi/alcohol denat")
        if slot == "treatment" and harsh:
            reasons.append("Treatment iritatif ditunda untuk kulit sensitif pada MVP")
    allergies = allergy_matches(product, answers.get("allergies", []))
    if allergies:
        reasons.append("Cocok dengan alergi yang diisi: " + ", ".join(allergies))
    return reasons


def is_safe(product, answers, slot, *, allow_test_products=False):
    """Nama mengikuti kontrak guide; True hanya berarti lolos filter MVP."""
    return not rejection_reasons(product, answers, slot, allow_test_products=allow_test_products)


def _validate_cv(cv):
    acne = cv.get("acne", {})
    count, level = acne.get("count"), acne.get("level")
    if count is not None and (type(count) is not int or count < 0):
        raise ValueError("Jumlah lesi harus integer >= 0, atau None jika model belum tersedia.")
    if level is not None and (type(level) is not int or level not in range(4)):
        raise ValueError("Level jerawat harus integer 0..3, atau None jika belum dianalisis.")
    pigmentation = cv.get("pigmentation", {}).get("area_pct")
    if pigmentation is not None:
        if (isinstance(pigmentation, bool) or not isinstance(pigmentation, (int, float))
                or not math.isfinite(pigmentation) or not 0 <= pigmentation <= 100):
            raise ValueError("area_pct harus 0..100, atau None jika model belum tersedia.")
    return level, pigmentation


def recommend(cv, answers, products, *, allow_test_products=False):
    """Kuesioner menentukan skin type. Keluaran model hanya fallback bila tidak diisi."""
    if cv.get("quality", {}).get("face_found") is False or cv.get("quality", {}).get("passed") is False:
        raise ValueError("Foto gagal pemeriksaan kualitas; rekomendasi dibatalkan.")
    skin = answers.get("skin_type") or cv.get("skin_type", {}).get("label")
    if skin not in SKIN_NEEDS:
        raise ValueError("Isi skin_type: oily, dry, normal, atau combination.")
    age = answers.get("age")
    if age is not None and (type(age) is not int or not 18 <= age <= 100):
        raise ValueError("Demo ini dibatasi untuk usia dewasa 18..100 tahun.")
    acne_level, pigmentation = _validate_cv(cv)
    answers = {**answers, "skin_type": skin}
    pig = pigmentation is not None and pigmentation >= PIG_THRESHOLD
    msgs = ["Bukan diagnosis medis. Lolos filter bukan jaminan keamanan atau kecocokan produk."]
    if allow_test_products:
        msgs.insert(0, "MODE SIMULASI: produk uji fiktif; bukan rekomendasi produk asli.")
    if cv.get("mode") == "simulation":
        msgs.insert(0, "MODE SIMULASI: angka CV adalah data uji, bukan hasil model.")
    needs = ACNE_NEEDS.get(acne_level, []) + SKIN_NEEDS[skin]
    if pig:
        needs += PIG_NEEDS
    if acne_level is None:
        msgs.append("Jerawat belum dianalisis; tidak dianggap level 0.")
    if pigmentation is None:
        msgs.append("Flek belum dianalisis; tidak dianggap area 0%.")
    treatment_allowed = acne_level != 3
    if acne_level == 3:
        needs = [n for n in needs if n not in HARSH]
        msgs.append("Jerawat level tinggi menurut skala proyek: konsultasikan ke dokter kulit. Hanya perawatan dasar ditampilkan.")
    elif acne_level == 2:
        msgs.append("Jika jerawat menetap, memburuk, atau berbekas, konsultasikan ke dokter kulit.")
    if answers.get("pregnant") or answers.get("breastfeeding"):
        treatment_allowed = False
        needs = [n for n in needs if n not in HARSH | PREGNANCY_AVOID]
        msgs.append("Hamil/menyusui: MVP menunda treatment dan menyaring retinoid/hydroquinone. Konsultasikan perawatan aktif ke dokter; ini kebijakan konservatif proyek.")
    if answers.get("sensitive"):
        needs = [n for n in needs if n not in HARSH]
        msgs.append("Kulit sensitif: produk berpewangi, alcohol denat, dan treatment iritatif disisihkan oleh filter MVP.")
    allergy_families = {_family(x) for x in _allergy_terms(answers.get("allergies"))}
    needs = list(dict.fromkeys(n for n in needs if n not in allergy_families))
    if allergy_families:
        msgs.append("Pencocokan alergi memakai teks INCI dan alias terbatas; selalu periksa kemasan terbaru.")
    routine, alternatives, reasons_by_slot, exclusions = {}, {}, {}, {}
    for slot in SLOTS:
        if slot == "treatment" and not treatment_allowed:
            continue
        candidates = []
        exclusions[slot] = {}
        for product in products:
            if product.get("category") != slot:
                continue
            rejected = rejection_reasons(product, answers, slot, allow_test_products=allow_test_products)
            score = len(effective_actives(product) & set(needs))
            if slot == "treatment" and score == 0:
                rejected.append("Tidak cocok dengan kandidat kebutuhan bahan aktif")
            if rejected:
                exclusions[slot][product["id"]] = rejected
            else:
                priority = sum(len(needs) - i for i, need in enumerate(needs)
                               if need in effective_actives(product))
                candidates.append(((score, priority), product))
        # Jumlah tag cocok, prioritas needs, lalu urutan CSV; bukan peringkat klinis.
        ranked = sorted(candidates, key=lambda item: item[0], reverse=True)
        chosen = ranked[0][1] if ranked else None
        routine[slot] = chosen
        alternatives[slot] = [product for _, product in ranked[1:]]
        if chosen:
            matched = sorted(effective_actives(chosen) & set(needs))
            reasons_by_slot[slot] = ["Lolos filter MVP dan cocok dengan tipe kulit"]
            if matched:
                reasons_by_slot[slot].append("Tag yang cocok: " + ", ".join(matched))
        else:
            reasons_by_slot[slot] = ["Tidak ada kandidat yang lolos filter"]
            msgs.append(f"Tidak ada produk {slot} yang lolos filter pada katalog saat ini.")
    if pig:
        msgs.append("Flek di atas ambang proyek: perhatikan perlindungan matahari, termasuk sunscreen di pagi hari.")
    return {"skin_type": skin, "needs": needs, "routine": routine, "alternatives": alternatives,
            "messages": msgs,
            "reasons": reasons_by_slot, "exclusions": exclusions,
            "mode": "simulation" if allow_test_products or cv.get("mode") == "simulation" else "catalog"}
