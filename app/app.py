"""Consulify — Streamlit host for the local, three-step skin check."""
import base64
from io import BytesIO
from pathlib import Path
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError
import streamlit as st
from streamlit.components.v1 import declare_component

from pipeline import MODEL_DIR, analyze, quality_check
from pipeline_dummy import SCENARIOS, analyze as simulate
from rules import bpom_ok, load_products, recommend

MAX_PHOTO_BYTES = 10_000_000
MAX_PHOTO_PIXELS = 20_000_000
PRODUCT_FIELDS = ("name", "bpom", "bpom_checked_at", "bpom_registry_status",
                  "inci_source_url", "bpom_source_url")

ASSETS_DIR = Path(__file__).with_name("art")

st.set_page_config(
    page_title="Consulify · Cek kulit",
    page_icon=str(ASSETS_DIR / "favicon.png"),
    layout="wide",
)
st.html("""<style>
[data-testid="stHeader"], [data-testid="stToolbar"] {display:none}
[data-testid="stMainBlockContainer"] {padding:0; max-width:none}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {gap:0}
iframe[title$=".skin_check"] {height:100vh!important;height:100dvh!important;display:block}
</style>""")
skin_check = declare_component("skin_check", path=ASSETS_DIR)


def read_photo(encoded):
    if not isinstance(encoded, str) or len(encoded) > 4 * ((MAX_PHOTO_BYTES + 2) // 3):
        raise ValueError("Pilih foto berukuran maksimal 10 MB.")
    data = base64.b64decode(encoded, validate=True)
    if len(data) > MAX_PHOTO_BYTES:
        raise ValueError("Ukuran foto melebihi 10 MB. Kecilkan foto lalu coba lagi.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        try:
            with Image.open(BytesIO(data), formats=["JPEG", "PNG"]) as source:
                if source.width * source.height > MAX_PHOTO_PIXELS:
                    raise ValueError("Resolusi foto maksimal 20 megapiksel. Kecilkan foto lalu coba lagi.")
                image = ImageOps.exif_transpose(source).convert("RGB")
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("Foto tidak dapat dibaca. Pilih foto JPG atau PNG lain.") from exc
        except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
            raise ValueError("Resolusi foto terlalu besar. Pilih foto maksimal 20 megapiksel.") from exc
    passed, message = quality_check(image)
    if not passed:
        raise ValueError(message)
    return image


def encode_preview(preview):
    preview.thumbnail((1600, 1600))
    buffer = BytesIO()
    preview.save(buffer, format="JPEG", quality=90)
    return base64.b64encode(buffer.getvalue()).decode("ascii")


def product_details(product):
    return {field: product[field] for field in PRODUCT_FIELDS}


def analyze_request(request):
    image = read_photo(request["photo"])
    if request["mode"] == "simulation":
        cv = simulate(image, request["scenario"])
    elif request["mode"] == "model":
        cv = analyze(image)
    else:
        raise ValueError("Pilih mode analisis.")
    products = load_products()
    result = recommend(cv, request["answers"], products)
    # Send only the fields the result view needs. Product tags are Python sets.
    result["routine"] = {
        slot: product_details(product) if product else None
        for slot, product in result["routine"].items()
    }
    result["alternatives"] = {
        slot: [product_details(product) for product in choices]
        for slot, choices in result["alternatives"].items()
    }
    annotated = cv.pop("annotated_image", None)
    if annotated is not None:
        cv["preview"] = encode_preview(Image.fromarray(annotated))
    pigmentation = cv.pop("pigmentation_image", None)
    if pigmentation is not None:
        cv["pigmentation"]["preview"] = encode_preview(pigmentation)
    return {"cv": cv, "result": result, "names": {p["id"]: p["name"] for p in products}}


def on_request():
    request = st.session_state.skin_ui
    if not request or request.get("action") == "clear":
        st.session_state.pop("reply", None)
        return
    try:
        response = analyze_request(request)
    except (OSError, ValueError, RuntimeError, TypeError, KeyError) as exc:
        response = {"error": str(exc)}
    st.session_state.reply = {"id": request["id"], **response}


try:
    catalog = load_products()
    catalog_status = f"{len(catalog)} produk dalam katalog. {sum(bpom_ok(p) for p in catalog)} memenuhi pemeriksaan metadata BPOM."
except (OSError, ValueError) as error:
    catalog_status = f"Katalog belum dapat dibaca. {error}"

skin_check(key="skin_ui", on_change=on_request, scenarios=list(SCENARIOS),
           model_available=(MODEL_DIR / "acne.pt").is_file(),
           optional_models={name: (MODEL_DIR / f"{name}.pt").is_file()
                            for name in ("skin_type", "pigmentation")},
           catalog=catalog_status,
           reply=st.session_state.get("reply"), tab_index=0)
