"""Synthetic constant-color images for upload-size boundary QA, not face data."""
from pathlib import Path
from PIL import Image

target = Path(__file__).with_name("fixtures")
for name, size in [("exact-20mp.png", (5000, 4000)), ("over-20mp.png", (5000, 4001))]:
    Image.new("RGB", size, (150, 150, 150)).save(target / name)
    print(name, size)
