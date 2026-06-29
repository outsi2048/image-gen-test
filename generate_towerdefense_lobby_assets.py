from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageDraw, ImageFilter


@dataclass(frozen=True)
class LobbyAssetSpec:
    name: str
    size: tuple[int, int]


class ColorKit:
    # 集中管理颜色，后续换皮只改这里，不需要碰绘制流程。
    sky_top = (34, 44, 83)
    sky_mid = (85, 71, 111)
    sky_bottom = (241, 165, 103)
    wood_dark = (90, 49, 28, 255)
    wood_mid = (141, 82, 42, 255)
    wood_light = (214, 151, 79, 255)
    parchment = (253, 222, 151, 255)
    parchment_shadow = (178, 111, 56, 255)
    gold = (247, 186, 58, 255)
    gold_dark = (175, 104, 26, 255)
    blue = (52, 114, 190, 255)
    green = (75, 189, 104, 255)
    red = (207, 73, 54, 255)
    purple = (140, 77, 203, 255)


class DrawTools:
    def __init__(self, image: Image.Image):
        self.image = image
        self.draw = ImageDraw.Draw(image, "RGBA")

    def polygon_shadow(self, points: Sequence[tuple[float, float]], color=(0, 0, 0, 72), blur=12):
        shadow = Image.new("RGBA", self.image.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow, "RGBA").polygon(points, fill=color)
        self.image.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(blur)))

    def rounded_panel(self, xy: tuple[int, int, int, int], radius: int, fill, outline, width=4):
        x1, y1, x2, y2 = xy
        self.draw.rounded_rectangle((x1, y1, x2, y2), radius=radius, fill=fill)
        for i in range(width):
            self.draw.rounded_rectangle(
                (x1 + i, y1 + i, x2 - i, y2 - i),
                radius=max(1, radius - i),
                outline=outline,
            )

    def gem(self, cx: int, cy: int, r: int, color):
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        self.draw.polygon(pts, fill=color)
        self.draw.line(pts + [pts[0]], fill=(255, 245, 190, 180), width=max(2, r // 8))
        self.draw.polygon([(cx, cy - r), (cx + r // 2, cy), (cx, cy + r // 3), (cx - r // 2, cy)], fill=(255, 255, 255, 54))


class BackgroundPainter:
    def __init__(self, width: int = 1658, height: int = 949, seed: int = 20260604):
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.tools = DrawTools(self.image)

    def paint(self) -> Image.Image:
        self.paint_sky()
        self.paint_mountains()
        self.paint_village()
        self.paint_ground()
        self.paint_path()
        self.paint_trees()
        self.paint_lamps()
        self.paint_glow()
        return self.image.convert("RGB")

    def paint_sky(self):
        px = self.image.load()
        for y in range(self.height):
            t = y / max(1, self.height - 1)
            top_mix = min(1, t * 1.7)
            a = self.mix(ColorKit.sky_top, ColorKit.sky_mid, top_mix)
            b = self.mix(ColorKit.sky_mid, ColorKit.sky_bottom, max(0, t - 0.42) * 1.8)
            c = self.mix(a, b, max(0, t - 0.35) * 1.1)
            for x in range(self.width):
                px[x, y] = (*c, 255)
        self.tools.draw.ellipse((1190, 82, 1315, 207), fill=(255, 219, 135, 238))
        for _ in range(92):
            x = self.rng.randrange(0, self.width)
            y = self.rng.randrange(24, 370)
            r = self.rng.choice([1, 1, 1, 2])
            self.tools.draw.ellipse((x, y, x + r, y + r), fill=(255, 232, 159, self.rng.randrange(120, 230)))

    def paint_mountains(self):
        ranges = [
            ((0, 520), (230, 330), (510, 535), (760, 320), (1030, 535), (1250, 318), (1658, 545)),
            ((0, 610), (210, 420), (430, 620), (620, 360), (850, 615), (1190, 292), (1658, 610)),
        ]
        colors = [(33, 49, 85, 150), (29, 54, 77, 205)]
        for pts, color in zip(ranges, colors):
            self.tools.draw.polygon(list(pts) + [(self.width, self.height), (0, self.height)], fill=color)

    def paint_village(self):
        for x, y, s, roof in [(125, 565, 0.95, ColorKit.red), (1260, 482, 1.1, ColorKit.purple), (980, 660, 0.66, ColorKit.red)]:
            self.house(x, y, s, roof)
        for x, y, s in [(1485, 610, 0.9), (70, 650, 0.78), (1380, 710, 0.62)]:
            self.distant_house(x, y, s)

    def paint_ground(self):
        d = self.tools.draw
        d.ellipse((-210, 515, 1868, 1190), fill=(40, 113, 69, 255))
        d.ellipse((-90, 575, 1740, 1100), fill=(48, 137, 76, 230))
        d.ellipse((165, 590, 1505, 1048), fill=(62, 153, 83, 180))

    def paint_path(self):
        d = self.tools.draw
        pts = [(840, 949), (1010, 949), (940, 760), (895, 610), (878, 455), (850, 455), (825, 630), (760, 805)]
        d.polygon(pts, fill=(183, 145, 91, 255))
        d.line([(890, 450), (884, 620), (874, 765), (870, 949)], fill=(108, 80, 55, 95), width=6)
        for i in range(44):
            y = 470 + i * 10
            x = 858 + int(math.sin(i * 0.8) * 10)
            d.ellipse((x - 12, y - 3, x + 14, y + 5), fill=(224, 190, 129, 95))

    def paint_trees(self):
        positions = [(75, 550, .8), (235, 735, .8), (385, 610, .9), (515, 690, .75), (650, 790, 1.0), (735, 605, .75), (840, 620, .75), (925, 735, .75), (1035, 650, .82), (1125, 772, .9), (1265, 720, .82), (1390, 580, .74), (1520, 635, .7)]
        for x, y, s in positions:
            self.tree(x, y, s)
        for x, y in [(440, 835), (1165, 775), (265, 880)]:
            for i in range(5):
                self.tools.draw.ellipse((x + i * 26, y + self.rng.randrange(-8, 9), x + 52 + i * 26, y + 44), fill=(74, 165, 92, 205))

    def paint_lamps(self):
        for x, y in [(620, 690), (958, 585), (1450, 655)]:
            self.tools.draw.rectangle((x - 3, y, x + 3, y + 78), fill=(92, 49, 35, 220))
            self.tools.draw.ellipse((x - 17, y - 18, x + 17, y + 16), fill=(255, 194, 84, 238))

    def paint_glow(self):
        glow = Image.new("RGBA", self.image.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow, "RGBA")
        for x, y, r in [(1255, 150, 210), (1260, 570, 120), (160, 660, 95), (1000, 690, 80)]:
            gd.ellipse((x - r, y - r, x + r, y + r), fill=(255, 186, 90, 28))
        self.image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(38)))

    def house(self, x: int, y: int, s: float, roof):
        d = self.tools.draw
        w, h = int(190 * s), int(120 * s)
        self.tools.polygon_shadow([(x - 14, y + h), (x + w + 14, y + h), (x + w - 15, y + h + 24), (x - 35, y + h + 22)])
        d.rectangle((x, y, x + w, y + h), fill=(148, 91, 48, 255))
        d.polygon([(x - 22, y + 15), (x + w // 2, y - int(65 * s)), (x + w + 22, y + 15)], fill=roof)
        d.line((x - 22, y + 15, x + w + 22, y + 15), fill=(246, 170, 76, 255), width=max(3, int(4 * s)))
        for dx in [w * 0.25, w * 0.62]:
            cx, cy = int(x + dx), int(y + h * 0.52)
            d.ellipse((cx - 30 * s, cy - 30 * s, cx + 30 * s, cy + 30 * s), fill=(255, 201, 92, 230))
            d.line((cx, cy - 24 * s, cx, cy + 24 * s), fill=(93, 53, 31, 190), width=2)
            d.line((cx - 24 * s, cy, cx + 24 * s, cy), fill=(93, 53, 31, 190), width=2)

    def distant_house(self, x: int, y: int, s: float):
        d = self.tools.draw
        w, h = int(128 * s), int(96 * s)
        d.rectangle((x, y, x + w, y + h), fill=(77, 58, 64, 210))
        d.polygon([(x - 12, y + 12), (x + w // 2, y - int(42 * s)), (x + w + 12, y + 12)], fill=(54, 67, 101, 225))
        d.rectangle((x + w * .38, y + h * .36, x + w * .56, y + h * .58), fill=(255, 196, 95, 170))

    def tree(self, x: int, y: int, s: float):
        d = self.tools.draw
        d.rectangle((x - 8 * s, y - 20 * s, x + 8 * s, y + 54 * s), fill=(71, 48, 34, 210))
        for j, color in enumerate([(36, 112, 78, 235), (49, 145, 91, 232), (72, 169, 104, 220)]):
            yy = y - 80 * s + j * 40 * s
            d.polygon([(x, yy), (x - 42 * s, yy + 72 * s), (x + 42 * s, yy + 72 * s)], fill=color)

    @staticmethod
    def mix(a: Sequence[int], b: Sequence[int], t: float) -> tuple[int, int, int]:
        t = max(0, min(1, t))
        return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


class LobbyWidgetPainter:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir

    def paint_all(self):
        specs = [
            LobbyAssetSpec("profile_badge", (360, 118)),
            LobbyAssetSpec("resource_bar", (760, 96)),
            LobbyAssetSpec("tower_board", (620, 430)),
            LobbyAssetSpec("start_badge", (440, 330)),
            LobbyAssetSpec("shop_badge", (280, 190)),
            LobbyAssetSpec("quest_panel", (240, 138)),
            LobbyAssetSpec("daily_panel", (240, 138)),
            LobbyAssetSpec("event_panel", (240, 138)),
            LobbyAssetSpec("progress_bar", (720, 134)),
        ]
        for spec in specs:
            getattr(self, f"paint_{spec.name}")(spec.size).save(self.output_dir / f"{spec.name}.png")

    def canvas(self, size: tuple[int, int]) -> tuple[Image.Image, DrawTools]:
        img = Image.new("RGBA", size, (0, 0, 0, 0))
        return img, DrawTools(img)

    def paint_profile_badge(self, size):
        img, t = self.canvas(size)
        w, h = size
        t.rounded_panel((26, 16, w - 8, h - 18), 28, ColorKit.wood_dark, ColorKit.gold, 5)
        t.draw.ellipse((4, 4, 104, 104), fill=(133, 82, 44, 255), outline=ColorKit.gold, width=5)
        t.draw.ellipse((24, 24, 84, 84), fill=(238, 199, 129, 255))
        t.draw.polygon([(48, 26), (72, 52), (48, 78), (24, 52)], fill=ColorKit.green)
        t.draw.rounded_rectangle((110, 66, 318, 84), 9, fill=(55, 32, 24, 255))
        t.draw.rounded_rectangle((112, 68, 218, 82), 7, fill=(238, 184, 56, 255))
        return img

    def paint_resource_bar(self, size):
        img, t = self.canvas(size)
        w, h = size
        t.rounded_panel((8, 8, w - 8, h - 10), 28, ColorKit.wood_dark, ColorKit.gold_dark, 5)
        for i, color in enumerate([ColorKit.red, ColorKit.gold, ColorKit.purple]):
            x = 48 + i * 245
            t.gem(x, h // 2, 26, color)
            t.draw.rounded_rectangle((x + 36, 25, x + 186, h - 24), 16, fill=(48, 27, 25, 245))
        t.draw.ellipse((w - 58, 26, w - 20, 64), fill=ColorKit.gold)
        t.draw.line((w - 39, 34, w - 39, 56), fill=(255, 244, 194, 230), width=5)
        t.draw.line((w - 50, 45, w - 28, 45), fill=(255, 244, 194, 230), width=5)
        return img

    def paint_tower_board(self, size):
        img, t = self.canvas(size)
        w, h = size
        t.rounded_panel((8, 8, w - 8, h - 8), 32, ColorKit.parchment, ColorKit.wood_mid, 7)
        t.draw.rounded_rectangle((28, 24, w - 28, 112), 24, fill=(255, 238, 183, 230))
        for i in range(4):
            x = 42 + i * 140
            t.draw.rounded_rectangle((x, 82, x + 104, 310), 18, fill=(103, 61, 36, 245), outline=ColorKit.gold, width=4)
            t.draw.ellipse((x + 28, 128, x + 76, 176), fill=[ColorKit.green, ColorKit.blue, ColorKit.red, ColorKit.purple][i])
            t.draw.rounded_rectangle((x + 18, 276, x + 86, 294), 8, fill=(52, 32, 24, 245))
        t.draw.rounded_rectangle((40, 330, w - 40, 390), 18, fill=(139, 84, 45, 190), outline=(244, 190, 101, 190), width=3)
        return img

    def paint_start_badge(self, size):
        img, t = self.canvas(size)
        w, h = size
        shield = [(w * .5, 12), (w - 46, 62), (w - 70, 218), (w * .5, h - 20), (70, 218), (46, 62)]
        t.polygon_shadow(shield, blur=10)
        t.draw.polygon(shield, fill=ColorKit.gold, outline=ColorKit.gold_dark)
        inner = [(w * .5, 46), (w - 88, 86), (w - 104, 198), (w * .5, h - 68), (104, 198), (88, 86)]
        t.draw.polygon(inner, fill=(255, 211, 86, 255))
        t.draw.rounded_rectangle((130, 120, w - 130, 178), 22, fill=(116, 59, 28, 245))
        t.draw.rectangle((210, 82, 230, 216), fill=(255, 238, 174, 150))
        return img

    def paint_shop_badge(self, size):
        img, t = self.canvas(size)
        w, h = size
        t.rounded_panel((26, 70, w - 18, h - 14), 18, ColorKit.parchment, ColorKit.wood_mid, 5)
        t.draw.polygon([(20, 82), (w // 2, 26), (w - 8, 82)], fill=(202, 78, 54, 255))
        t.draw.rectangle((54, 104, w - 48, h - 32), fill=(142, 83, 44, 255))
        t.draw.ellipse((106, 112, 154, 160), fill=(255, 205, 93, 230))
        return img

    def paint_quest_panel(self, size):
        return self.small_side_panel(size, ColorKit.parchment, ColorKit.gold, "scroll")

    def paint_daily_panel(self, size):
        return self.small_side_panel(size, ColorKit.parchment, ColorKit.red, "gift")

    def paint_event_panel(self, size):
        return self.small_side_panel(size, ColorKit.parchment, ColorKit.purple, "spark")

    def paint_progress_bar(self, size):
        img, t = self.canvas(size)
        w, h = size
        t.rounded_panel((8, 8, w - 8, h - 8), 22, ColorKit.wood_mid, ColorKit.gold_dark, 5)
        t.draw.rounded_rectangle((138, 48, w - 132, 76), 14, fill=(63, 43, 28, 255))
        t.draw.rounded_rectangle((146, 53, 360, 71), 9, fill=(101, 213, 76, 255))
        for x, color in [(86, ColorKit.gold), (400, ColorKit.wood_light), (560, ColorKit.gold)]:
            t.draw.rounded_rectangle((x - 34, 34, x + 34, 96), 14, fill=color, outline=ColorKit.gold_dark, width=4)
        return img

    def small_side_panel(self, size, fill, accent, icon):
        img, t = self.canvas(size)
        w, h = size
        t.rounded_panel((8, 8, w - 8, h - 8), 18, fill, ColorKit.wood_mid, 5)
        t.draw.ellipse((w - 35, 16, w - 13, 38), fill=ColorKit.red, outline=(120, 35, 30, 255), width=3)
        cx, cy = 74, h // 2
        if icon == "scroll":
            t.draw.rounded_rectangle((cx - 26, cy - 32, cx + 28, cy + 30), 8, fill=(248, 220, 159, 255), outline=accent, width=4)
            t.draw.line((cx - 16, cy - 6, cx + 16, cy - 6), fill=ColorKit.wood_dark, width=3)
        elif icon == "gift":
            t.draw.rectangle((cx - 30, cy - 8, cx + 30, cy + 34), fill=accent)
            t.draw.rectangle((cx - 6, cy - 8, cx + 6, cy + 34), fill=ColorKit.gold)
            t.draw.rectangle((cx - 36, cy - 22, cx + 36, cy - 6), fill=ColorKit.gold)
        else:
            for a in range(0, 360, 45):
                x = cx + math.cos(math.radians(a)) * 28
                y = cy + math.sin(math.radians(a)) * 28
                t.draw.line((cx, cy, x, y), fill=accent, width=5)
            t.draw.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=ColorKit.gold)
        return img


class AssetExporter:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir

    def export(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        BackgroundPainter().paint().save(self.output_dir / "lobby_cute_fantasy_clean.png", optimize=True)
        LobbyWidgetPainter(self.output_dir).paint_all()
        self.write_manifest()

    def write_manifest(self):
        text = "\n".join([
            "TowerDefense lobby assets",
            "Generated locally because the remote image group currently returns 403.",
            "The background intentionally contains no UI, text, icons, or interactive markers.",
            "Transparent widgets keep the existing Cocos resource names and dimensions.",
            "",
        ])
        (self.output_dir / "README.txt").write_text(text, encoding="utf-8")


def main():
    out = Path(__file__).resolve().parent / "outputs" / "towerdefense-lobby-assets"
    AssetExporter(out).export()
    print(f"Generated lobby assets: {out}")


if __name__ == "__main__":
    main()
