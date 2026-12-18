"""Sambungan model lokal opsional. Tidak melakukan fallback diam-diam ke dummy."""
from functools import lru_cache
import json
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageStat

MODEL_DIR = Path(__file__).with_name("models")
CONFIG_PATH = Path(__file__).with_name("model_config.json")


def config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def acne_level(count, cuts=(5, 20, 50)):
    if type(count) is not int or count < 0:
        raise ValueError("Jumlah lesi harus integer >= 0.")
    if len(cuts) != 3 or any(type(x) is not int or x < 0 for x in cuts) or list(cuts) != sorted(set(cuts)):
        raise ValueError("acne_cuts harus tiga integer nonnegatif yang naik ketat.")
    return sum(count > cut for cut in cuts)


def quality_check(image):
    """Hanya ukuran/kecerahan; tidak menyatakan wajah ditemukan."""
    cfg = config()
    if min(image.size) < cfg["min_side"]:
        return False, f"Sisi terpendek foto minimal {cfg['min_side']} piksel."
    brightness = ImageStat.Stat(image.convert("L")).mean[0]
    if not cfg["dark"] <= brightness <= cfg["bright"]:
        return False, "Foto terlalu gelap/terang menurut cek sederhana. Coba pencahayaan yang merata."
    return True, "Lolos pemeriksaan ukuran dan kecerahan; wajah tidak diperiksa otomatis."


@lru_cache(maxsize=6)
def _load_model(path, modified_at):
    # Load local checkpoints with Ultralytics' restricted loader.
    os.environ.setdefault("ULTRALYTICS_SAFE_LOAD", "true")
    os.environ.setdefault("YOLO_OFFLINE", "true")
    os.environ.setdefault("YOLO_AUTOINSTALL", "false")
    try:
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("Pasang requirements-models.txt untuk memakai model lokal.") from exc
    # Hanya muat file bobot tepercaya dari Jalur A.
    try:
        return YOLO(path)
    except Exception as exc:
        raise RuntimeError(f"Bobot {Path(path).name} tidak dapat dimuat. Periksa file dan versi dependensi dari Jalur A.") from exc


def _model(name):
    path = MODEL_DIR / f"{name}.pt"
    if not path.is_file():
        return None
    return _load_model(str(path), path.stat().st_mtime_ns)


def _predict(model, image, name, **kwargs):
    """Batasi kegagalan pustaka model ke pesan yang dapat dipulihkan UI."""
    try:
        return model.predict(image.convert("RGB"), device="cpu", verbose=False, **kwargs)[0]
    except Exception as exc:
        raise RuntimeError(f"Inferensi {name} gagal. Periksa bobot dan dependensi Jalur A lalu coba lagi.") from exc


def pigment_mask(result, size, classes):
    """Gabungkan poligon kelas flek pada resolusi foto asli."""
    unknown = set(classes) - set(result.names.values())
    if unknown:
        raise ValueError(f"pig_classes tidak ada di model: {sorted(unknown)}. Kelas tersedia: {result.names}")
    mask = Image.new("L", size)
    if result.masks is None:
        return mask
    draw = ImageDraw.Draw(mask)
    for polygon, class_id in zip(result.masks.xy, result.boxes.cls.tolist()):
        if result.names[int(class_id)] in classes and len(polygon) >= 3:
            draw.polygon([(float(x), float(y)) for x, y in polygon], fill=255)
    return mask


def mask_area_pct(mask):
    return 100 * mask.histogram()[255] / (mask.width * mask.height)


def pigment_area_pct(result, size, classes):
    """Persentase gabungan mask terhadap seluruh foto."""
    return mask_area_pct(pigment_mask(result, size, classes))


def pigment_preview(image, mask):
    preview = image.copy()
    preview.thumbnail((1600, 1600))
    if preview.size != mask.size:
        mask = mask.resize(preview.size, Image.Resampling.LANCZOS)
    alpha = mask.point(lambda value: round(value * 0.46))
    preview.paste((210, 43, 126), (0, 0, *preview.size), alpha)
    return preview


def analyze(image):
    passed, message = quality_check(image)
    result = {"mode": "model", "quality": {"passed": passed, "face_found": None},
              "skin_type": {"label": None, "confidence": None},
              "acne": {"count": None, "level": None}, "pigmentation": {"area_pct": None},
              "notes": [message]}
    if not passed:
        return result
    cfg = config()
    acne_level(0, cfg["acne_cuts"])  # validasi ambang sebelum inferensi
    acne = _model("acne")
    if acne is None:
        raise FileNotFoundError("Model jerawat belum ada. Salin acne.pt dari Jalur A ke app/models/ atau pilih Simulasi.")
    if acne.task != "detect":
        raise ValueError("acne.pt harus model deteksi, bukan klasifikasi/segmentasi.")
    detection = _predict(acne, image, "jerawat", conf=cfg["acne_conf"])
    count = len(detection.boxes)
    result["acne"] = {"count": count, "level": acne_level(count, cfg["acne_cuts"])}
    result["annotated_image"] = detection.plot()[:, :, ::-1]  # BGR -> RGB untuk UI
    try:
        skin_model = _model("skin_type")
        if skin_model is None:
            result["notes"].append("Model tipe kulit belum tersedia; gunakan hasil kuesioner.")
        else:
            if skin_model.task != "classify":
                raise ValueError("skin_type.pt harus model klasifikasi.")
            classification = _predict(skin_model, image, "tipe kulit")
            result["skin_type"] = {"label": classification.names[classification.probs.top1],
                                   "confidence": float(classification.probs.top1conf)}
    except (OSError, ValueError, RuntimeError) as exc:
        result["notes"].append(f"Prediksi tipe kulit belum tersedia: {exc}")
    try:
        pigment_model = _model("pigmentation")
        if pigment_model is None:
            result["notes"].append("Model flek belum tersedia; persentase tidak ditampilkan sebagai 0%.")
        else:
            if pigment_model.task != "segment":
                raise ValueError("pigmentation.pt harus segmentasi untuk menghitung area; model bbox tidak menghasilkan persen area.")
            if not cfg["pig_classes"]:
                raise ValueError("Isi pig_classes sesuai nama kelas dataset Jalur A.")
            segmentation = _predict(pigment_model, image, "flek", conf=cfg["pig_conf"])
            mask = pigment_mask(segmentation, image.size, cfg["pig_classes"])
            area = mask_area_pct(mask)
            if area > 0:
                result["pigmentation_image"] = pigment_preview(image, mask)
            result["pigmentation"] = {"area_pct": area, "confidence_cutoff": cfg["pig_conf"]}
    except (OSError, ValueError, RuntimeError) as exc:
        result["notes"].append(f"Area flek belum tersedia: {exc}")
    return result
