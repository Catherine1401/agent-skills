import hashlib
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw


@dataclass
class Picture:
    number: int
    path: Path
    pages: list = field(default_factory=list)

    def label(self):
        return f"image {self.number}, pages {self.pages}"


# Tách ảnh nhúng, gộp ảnh trùng nội dung như logo lặp ở mỗi trang
def extract(pdf, out_dir):
    header_lines = 2
    out_dir.mkdir()
    subprocess.run(["pdfimages", "-png", pdf, out_dir / "i"], check=True)
    listing = subprocess.run(["pdfimages", "-list", pdf], check=True, capture_output=True, text=True).stdout
    by_hash = {}
    for line in listing.splitlines()[header_lines:]:
        page, number, kind = line.split()[:3]
        if kind == "smask":
            continue
        path = out_dir / f"i-{int(number):03d}.png"
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        picture = by_hash.setdefault(digest, Picture(int(number), path))
        if int(page) not in picture.pages:
            picture.pages.append(int(page))
    return list(by_hash.values())


def load_fitted(path, width):
    image = Image.open(path).convert("RGB")
    if image.width <= width:
        return image
    return image.resize((width, max(1, image.height * width // image.width)), Image.LANCZOS)


# Ghi nhãn số ảnh và số trang ngay trên từng ảnh để không phải tra ngược images.txt
def save_stack(group, target, width):
    strip, padding = 20, 4
    background, text_color = "lightgray", "black"
    canvas = Image.new("RGB", (width, sum(image.height + strip for _, image in group)), background)
    draw = ImageDraw.Draw(canvas)
    top = 0
    for picture, image in group:
        draw.text((padding, top + padding), picture.label(), fill=text_color)
        canvas.paste(image, (0, top + strip))
        top += image.height + strip
    canvas.save(target)


# Xếp chồng ảnh cho tới chiều cao tối đa để đọc ít file mà chữ vẫn rõ
def stack(pictures, out_dir):
    width, max_height = 1500, 1600
    out_dir.mkdir()
    groups, height = [], 0
    for picture in pictures:
        image = load_fitted(picture.path, width)
        if not groups or height + image.height > max_height:
            groups.append([])
            height = 0
        groups[-1].append((picture, image))
        height += image.height
    lines = []
    for index, group in enumerate(groups, 1):
        name = f"{index:03d}.png"
        save_stack(group, out_dir / name, width)
        lines += [f"{name}: {p.label()}" for p, _ in group]
    return lines


# Ghép ảnh trang thành tờ tổng quan để thấy bố cục và chú thích vẽ đè
def sheets(pages, out_dir):
    columns, per_sheet, width, height = 4, 8, 500, 707
    out_dir.mkdir()
    for start in range(0, len(pages), per_sheet):
        canvas = Image.new("RGB", (columns * width, per_sheet // columns * height), "white")
        for slot, path in enumerate(pages[start:start + per_sheet]):
            image = Image.open(path).convert("RGB")
            image.thumbnail((width, height), Image.LANCZOS)
            canvas.paste(image, (slot % columns * width, slot // columns * height))
        canvas.save(out_dir / f"{start // per_sheet + 1:03d}.png")
