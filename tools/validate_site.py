from collections import Counter
from pathlib import Path
import re
import sys

from lxml import etree, html


ROOT = Path(__file__).resolve().parents[1] / "Xinshi_Website"
errors: list[str] = []


def local_target(page: Path, value: str) -> Path | None:
    if not value or value.startswith(("http://", "https://", "tel:", "mailto:", "#", "data:")):
        return None
    clean = value.split("#", 1)[0].split("?", 1)[0]
    return (page.parent / clean).resolve()


for page in sorted(ROOT.glob("*.html")):
    parser = html.HTMLParser(recover=True)
    try:
        document = html.parse(str(page), parser).getroot()
    except etree.XMLSyntaxError as exc:
        errors.append(f"{page.name}: invalid HTML: {exc}")
        continue

    ids = [value for value in document.xpath("//@id") if value]
    duplicates = [value for value, count in Counter(ids).items() if count > 1]
    if duplicates:
        errors.append(f"{page.name}: duplicate IDs: {', '.join(duplicates)}")

    if len(document.xpath("//title")) != 1:
        errors.append(f"{page.name}: expected exactly one <title>")
    if len(document.xpath("//h1")) != 1:
        errors.append(f"{page.name}: expected exactly one <h1>")

    asset_values = document.xpath("//@src | //@data-src | //link[@rel='stylesheet']/@href")
    for value in asset_values:
        target = local_target(page, value)
        if target and not target.exists():
            errors.append(f"{page.name}: missing asset {value}")

    link_values = document.xpath("//a/@href")
    for value in link_values:
        target = local_target(page, value)
        if target and target.suffix.lower() in {".html", ""} and not target.exists():
            errors.append(f"{page.name}: broken local link {value}")

    for style_value in document.xpath("//@style"):
        for value in re.findall(r"url\(['\"]?([^'\")]+)", style_value):
            target = local_target(page, value)
            if target and not target.exists():
                errors.append(f"{page.name}: missing inline-style asset {value}")

css = (ROOT / "styles.css").read_text(encoding="utf-8")
if css.count("{") != css.count("}"):
    errors.append("styles.css: unbalanced braces")
if re.search(r"#(?:fff|ffffff|000|000000)\b", css, re.IGNORECASE):
    errors.append("styles.css: pure white or black color remains")

if errors:
    print("\n".join(f"ERROR: {message}" for message in errors))
    sys.exit(1)

print(f"Validated {len(list(ROOT.glob('*.html')))} HTML pages, local links, assets and CSS structure.")
