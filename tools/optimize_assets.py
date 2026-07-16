from pathlib import Path

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1] / "Xinshi_Website"


def convert(source: Path, destination: Path, max_size: tuple[int, int], quality: int) -> tuple[int, int]:
    with Image.open(source) as original:
        image = ImageOps.exif_transpose(original)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        if image.mode not in {"RGB", "RGBA"}:
            image = image.convert("RGBA" if "transparency" in image.info else "RGB")
        destination.parent.mkdir(parents=True, exist_ok=True)
        image.save(destination, "WEBP", quality=quality, method=6)
    return source.stat().st_size, destination.stat().st_size


tasks = [
    ("images/logo.png", "images/logo.webp", (180, 180), 88),
    ("images/ore1.jpg", "images/ore1.webp", (1600, 1000), 84),
    ("images/office1.jpg", "images/office1.webp", (1400, 900), 82),
    ("images/truck2.png", "images/truck2.webp", (900, 1200), 82),
    ("images/business.jpg", "images/business.webp", (1400, 1000), 82),
    ("images/liaison.jpg", "images/liaison.webp", (320, 460), 84),
    ("videos/factory9.jpg", "videos/factory9.webp", (1280, 960), 82),
]

for index in range(1, 7):
    tasks.append((f"images/product{index}.png", f"images/product{index}.webp", (720, 480), 84))

for stem in [*(f"factory{index}" for index in range(1, 9)), *(f"promo{index}" for index in range(1, 6))]:
    tasks.append((f"videos/{stem}.png", f"videos/{stem}.webp", (640, 900), 80))

source_total = 0
output_total = 0
for source_name, destination_name, max_size, quality in tasks:
    source = ROOT / source_name
    destination = ROOT / destination_name
    before, after = convert(source, destination, max_size, quality)
    source_total += before
    output_total += after
    print(f"{destination.relative_to(ROOT)}: {before / 1024:.0f} KB -> {after / 1024:.0f} KB")

saved_percent = (1 - output_total / source_total) * 100
print(f"Optimized assets: {source_total / 1024 / 1024:.2f} MB -> {output_total / 1024 / 1024:.2f} MB ({saved_percent:.1f}% smaller)")
