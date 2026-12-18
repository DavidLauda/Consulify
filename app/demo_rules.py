"""Demo terminal rule engine. Input CV selalu berlabel simulasi."""
import argparse
import json
from pathlib import Path

from rules import load_products, recommend


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", action="store_true", help="Pakai produk FIKTIF khusus uji")
    parser.add_argument("--skin", choices=["oily", "dry", "normal", "combination"], default="oily")
    parser.add_argument("--acne-level", type=int, choices=range(4), default=1)
    parser.add_argument("--pigmentation", type=float, default=0.0)
    parser.add_argument("--pregnant", action="store_true")
    parser.add_argument("--sensitive", action="store_true")
    parser.add_argument("--allergies", default="")
    args = parser.parse_args()
    products = load_products(Path(__file__).parent / "fixtures/products_test.csv") if args.fixtures else load_products()
    condition = {"mode": "simulation", "skin_type": {"label": "oily", "confidence": 0.55},
                 "acne": {"count": None, "level": args.acne_level},
                 "pigmentation": {"area_pct": args.pigmentation}}
    result = recommend(condition, {"skin_type": args.skin, "pregnant": args.pregnant,
                                  "sensitive": args.sensitive, "allergies": args.allergies},
                       products, allow_test_products=args.fixtures)
    print("MODE SIMULASI: kondisi CV adalah input uji, bukan hasil analisis foto.")
    print(json.dumps({"skin_type": result["skin_type"], "needs": result["needs"],
                      "routine": {slot: p["name"] if p else None for slot, p in result["routine"].items()},
                      "messages": result["messages"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
