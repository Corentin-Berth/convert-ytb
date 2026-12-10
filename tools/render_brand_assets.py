"""Rebuild the raster brand assets; keep these shapes aligned with src/brand.svg."""

from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
SCALE = 4
SIZE = 512


def render_mark(size: int) -> Image.Image:
    scale = size / SIZE
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)

    def box(values):
        return tuple(round(value * scale) for value in values)

    # Charcoal tile with a warm, softly lit video frame.
    draw.rounded_rectangle(box((12, 12, 500, 500)), radius=round(142 * scale), fill="#171C1E")
    x0, y0, x1, y1 = box((88, 74, 424, 320))
    gradient = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    pixels = gradient.load()
    top = (241, 116, 100)
    bottom = (219, 76, 67)
    for y in range(gradient.height):
        t = y / max(1, gradient.height - 1)
        color = tuple(round(a + (b - a) * t) for a, b in zip(top, bottom))
        for x in range(gradient.width):
            pixels[x, y] = (*color, 255)
    mask = Image.new("L", gradient.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, gradient.width - 1, gradient.height - 1),
                                           radius=round(52 * scale), fill=255)
    canvas.alpha_composite(Image.composite(gradient, Image.new("RGBA", gradient.size), mask), (x0, y0))

    draw = ImageDraw.Draw(canvas)
    triangle = [box((222, 139.5)), box((321.4, 191)), box((222, 242.5))]
    draw.polygon(triangle, fill="#F5EEE5")

    for x, top_y, bottom_y, color in [
        (112, 390, 424, "#F4EEE5"),
        (153, 362, 452, "#F4EEE5"),
        (194, 380, 434, "#F4EEE5"),
        (235, 344, 470, "#F28A72"),
        (276, 374, 440, "#F4EEE5"),
        (317, 356, 458, "#F4EEE5"),
        (358, 388, 426, "#F4EEE5"),
    ]:
        draw.rounded_rectangle(box((x, top_y, x + 22, bottom_y)), radius=round(11 * scale), fill=color)

    return canvas


def render_ui_icon(name: str, color: str, size: int = 64) -> Image.Image:
    scale = size / 64
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    stroke = 4.5

    def pt(x, y):
        return round(x * scale), round(y * scale)

    def line(points, width=stroke):
        draw.line([pt(x, y) for x, y in points], fill=color, width=max(1, round(width * scale)), joint="curve")

    def circle(bounds, fill=None, outline=color, width=stroke):
        draw.ellipse(tuple(round(value * scale) for value in bounds), fill=fill,
                     outline=outline, width=max(1, round(width * scale)))

    def rounded(bounds, radius, fill=None, outline=color, width=stroke):
        draw.rounded_rectangle(tuple(round(value * scale) for value in bounds), radius=round(radius * scale),
                               fill=fill, outline=outline, width=max(1, round(width * scale)))

    if name == "download":
        line([(32, 10), (32, 39)])
        line([(21, 29), (32, 40), (43, 29)])
        line([(14, 43), (14, 51), (17, 54), (47, 54), (50, 51), (50, 43)])
    elif name == "folder":
        line([(8, 18), (24, 18), (30, 24), (55, 24), (55, 48), (52, 52), (12, 52), (9, 49), (9, 20), (12, 17), (24, 17)])
        line([(9, 27), (55, 27)], width=3)
    elif name == "history":
        circle((13, 13, 51, 51), width=4)
        line([(32, 21), (32, 32), (40, 37)])
        line([(12, 16), (12, 8), (20, 8)])
    elif name == "paste":
        rounded((14, 17, 50, 55), 5)
        rounded((23, 10, 41, 20), 4, fill=color, outline=color)
        line([(22, 31), (42, 31)], width=3)
        line([(22, 40), (42, 40)], width=3)
        line([(22, 49), (35, 49)], width=3)
    elif name == "batch":
        for y in (17, 31, 45):
            circle((10, y - 2, 14, y + 2), fill=color, outline=color, width=1)
            line([(21, y), (53, y)], width=4)

    return image.resize((size, size), Image.Resampling.LANCZOS)


def main() -> None:
    hi_res = render_mark(SIZE * SCALE).resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    hi_res.save(ROOT / "src" / "app_logo.png", optimize=True)
    hi_res.save(ROOT / "icon.ico", format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    for name in ("batch", "download", "folder", "history", "paste"):
        render_ui_icon(name, "#675D55", 256).save(ROOT / "src" / f"{name}.png", optimize=True)
        render_ui_icon(name, "#F4EEE5", 256).save(ROOT / "src" / f"{name}_dark.png", optimize=True)


if __name__ == "__main__":
    main()
