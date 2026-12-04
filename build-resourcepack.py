"""Builds the CraftyBonk resource pack.

Generates the item textures (sword, bow, staff and the card icons), the item
models, the vanilla item-model definitions that route custom_model_data to them,
then zips everything into dist/CraftyBonk-ResourcePack.zip and prints the SHA-1.

Run: python tools/build-resourcepack.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "resourcepack"
DIST = ROOT / "dist"
SIZE = 32

# Rarity bands; the model id is the gear model base plus the rarity tier.
TIERS = 5
GEAR = {
    "sword": (1001, "netherite_sword", "blade"),
    "bow": (2001, "bow", "bow"),
    "staff": (3001, "blaze_rod", "staff"),
}
BLADE_COLOURS = [
    ((176, 184, 196), (222, 228, 236), (110, 118, 130)),   # common: steel
    ((198, 204, 210), (245, 248, 252), (120, 130, 142)),   # uncommon: bright steel
    ((92, 214, 214), (176, 255, 250), (36, 132, 138)),     # rare: prismarine
    ((150, 108, 224), (214, 178, 255), (78, 40, 148)),     # epic: amethyst
    ((236, 168, 58), (255, 228, 140), (126, 74, 16)),      # legendary: gold
]
CARD_COLOURS = [
    (198, 40, 40), (150, 40, 30), (40, 150, 190), (200, 90, 190),
    (70, 80, 96), (210, 176, 50), (220, 140, 40), (160, 30, 30),
    (210, 60, 60), (230, 120, 30), (230, 190, 40), (200, 50, 40),
    (70, 170, 80), (40, 140, 60), (90, 200, 110), (220, 200, 90),
]


def canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def shade(colour, factor: float):
    return tuple(max(0, min(255, int(channel * factor))) for channel in colour) + (255,)


def draw_sword(index: int) -> Image.Image:
    light, bright, dark = BLADE_COLOURS[index]
    image, draw = canvas()
    # Blade: a tapered diagonal from the handle to the tip.
    draw.polygon([(18, 26), (28, 12), (30, 10), (29, 8), (27, 8), (13, 22), (16, 27)], fill=bright)
    draw.polygon([(18, 26), (28, 12), (27, 13), (16, 25)], fill=light)
    draw.line([(17, 26), (27, 9)], fill=dark, width=1)
    # Crossguard.
    draw.line([(11, 24), (19, 16)], fill=(226, 178, 70, 255), width=3)
    # Grip and pommel.
    draw.line([(9, 27), (12, 24)], fill=(92, 58, 34, 255), width=3)
    draw.rectangle([(6, 27), (8, 29)], fill=(240, 200, 92, 255))
    return image


def draw_bow(index: int) -> Image.Image:
    light, bright, dark = BLADE_COLOURS[index]
    image, draw = canvas()
    # Curved limbs on the right, string on the left.
    draw.arc([(4, 1), (30, 30)], start=300, end=60, fill=bright, width=3)
    draw.arc([(7, 4), (27, 27)], start=310, end=50, fill=light, width=1)
    draw.line([(12, 3), (12, 28)], fill=(238, 238, 232, 255), width=1)
    # Grip.
    draw.rectangle([(20, 14), (23, 18)], fill=(96, 62, 36, 255))
    draw.line([(20, 15), (23, 15)], fill=dark, width=1)
    return image


def draw_staff(index: int) -> Image.Image:
    light, bright, dark = BLADE_COLOURS[index]
    image, draw = canvas()
    # Shaft.
    draw.line([(8, 29), (21, 14)], fill=(104, 70, 42, 255), width=3)
    draw.line([(9, 29), (21, 15)], fill=(140, 98, 60, 255), width=1)
    # Crystal head.
    draw.polygon([(23, 4), (28, 10), (23, 16), (18, 10)], fill=bright)
    draw.polygon([(23, 5), (27, 10), (23, 14)], fill=light)
    draw.polygon([(23, 6), (21, 10), (23, 14)], fill=dark)
    draw.line([(23, 10), (23, 17)], fill=bright, width=1)
    return image


def draw_emblem(draw: ImageDraw.ImageDraw, kind: int, colour) -> None:
    """A tiny, readable glyph per card, centred in the 32x32 canvas."""
    ink = (245, 245, 240, 255)
    if kind == 0:      # heart
        draw.polygon([(16, 24), (7, 15), (9, 9), (14, 9), (16, 12), (18, 9), (23, 9), (25, 15)], fill=ink)
    elif kind == 1:    # upright sword
        draw.line([(16, 7), (16, 22)], fill=ink, width=3)
        draw.line([(11, 17), (21, 17)], fill=ink, width=3)
        draw.line([(16, 22), (16, 25)], fill=ink, width=2)
    elif kind == 2:    # speed chevrons
        draw.line([(10, 11), (18, 16), (10, 21)], fill=ink, width=3)
        draw.line([(17, 11), (25, 16), (17, 21)], fill=ink, width=3)
    elif kind == 3:    # regeneration cross
        draw.rectangle([(14, 7), (19, 24)], fill=ink)
        draw.rectangle([(8, 13), (25, 18)], fill=ink)
    elif kind == 4:    # shield
        draw.polygon([(16, 6), (25, 9), (24, 19), (16, 26), (8, 19), (7, 9)], fill=ink)
        draw.polygon([(16, 9), (22, 11), (21, 18), (16, 23), (11, 18), (10, 11)], fill=colour)
    elif kind == 5:    # coin
        draw.ellipse([(8, 8), (24, 24)], outline=ink, width=3)
        draw.line([(16, 12), (16, 20)], fill=ink, width=2)
    elif kind == 6:    # reach arrow
        draw.line([(7, 16), (24, 16)], fill=ink, width=2)
        draw.polygon([(24, 16), (18, 12), (18, 20)], fill=ink)
        draw.rectangle([(6, 12), (9, 20)], outline=ink)
    elif kind == 7:    # heavy edge
        draw.polygon([(10, 25), (22, 7), (26, 11), (14, 27)], fill=ink)
        draw.line([(9, 23), (13, 27)], fill=ink, width=3)
    elif kind == 8:    # flurry
        draw.line([(8, 9), (20, 16), (8, 23)], fill=ink, width=3)
        draw.line([(15, 9), (27, 16), (15, 23)], fill=ink, width=3)
    elif kind == 9:    # flame
        draw.polygon([(16, 6), (23, 17), (21, 24), (16, 27), (11, 24), (9, 17)], fill=ink)
        draw.polygon([(16, 13), (20, 19), (18, 23), (16, 24), (14, 23), (12, 19)], fill=colour)
    elif kind == 10:   # lightning
        draw.polygon([(18, 6), (10, 17), (15, 17), (13, 26), (23, 13), (17, 13)], fill=ink)
    elif kind == 11:   # burst
        for angle in range(0, 360, 45):
            import math
            x = 16 + math.cos(math.radians(angle)) * 9
            y = 16 + math.sin(math.radians(angle)) * 9
            draw.line([(16, 16), (x, y)], fill=ink, width=2)
        draw.ellipse([(12, 12), (20, 20)], fill=ink)
    elif kind == 12:   # arrow
        draw.line([(8, 24), (24, 8)], fill=ink, width=2)
        draw.polygon([(24, 8), (16, 10), (22, 16)], fill=ink)
    elif kind == 13:   # double arrow
        draw.line([(6, 22), (20, 8)], fill=ink, width=2)
        draw.polygon([(20, 8), (13, 10), (18, 15)], fill=ink)
        draw.line([(12, 26), (26, 12)], fill=ink, width=2)
        draw.polygon([(26, 12), (19, 14), (24, 19)], fill=ink)
    elif kind == 14:   # split shot
        for offset in (-6, 0, 6):
            draw.line([(9, 23 + offset // 2), (23, 10 + offset)], fill=ink, width=2)
            draw.polygon([(23, 10 + offset), (16, 12 + offset), (21, 17 + offset)], fill=ink)
    else:              # hunter eye
        draw.polygon([(7, 16), (16, 9), (25, 16), (16, 23)], outline=ink, width=2)
        draw.ellipse([(13, 13), (19, 19)], fill=ink)


def draw_card(index: int) -> Image.Image:
    colour = CARD_COLOURS[index]
    image, draw = canvas()
    draw.rounded_rectangle([(3, 2), (28, 29)], radius=3, fill=(26, 22, 30, 255))
    draw.rounded_rectangle([(4, 3), (27, 28)], radius=2, outline=colour + (255,), width=2)
    draw.rectangle([(5, 5), (26, 7)], fill=colour + (255,))
    draw_emblem(draw, index, colour + (255,))
    return image


def write_png(path: Path, image: Image.Image) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def build() -> Path:
    if PACK.exists():
        shutil.rmtree(PACK)
    assets = PACK / "assets"
    textures = assets / "craftybonk" / "textures" / "item"
    models = assets / "craftybonk" / "models" / "item"
    definitions = assets / "minecraft" / "items"

    write_json(PACK / "pack.mcmeta", {
        "pack": {
            "pack_format": 88,
            "min_format": [88, 0],
            "max_format": [88, 0],
            "description": "§6CraftyBonk §7weapons and cards",
        }
    })

    # Weapons: five rarity models each.
    for family, (base, item, _) in GEAR.items():
        for tier in range(TIERS):
            texture = f"{family}_{tier + 1}"
            image = {"sword": draw_sword, "bow": draw_bow, "staff": draw_staff}[family](tier)
            write_png(textures / f"{texture}.png", image)
            write_json(models / f"{texture}.json", {
                "parent": "minecraft:item/handheld",
                "textures": {"layer0": f"craftybonk:item/{texture}"},
            })

    # Cards: one icon per enum ordinal.
    for index in range(16):
        write_png(textures / f"card_{index + 1}.png", draw_card(index))
        write_json(models / f"card_{index + 1}.json", {
            "parent": "minecraft:item/generated",
            "textures": {"layer0": f"craftybonk:item/card_{index + 1}"},
        })

    # Vanilla item definitions route custom_model_data to the models above.
    copies = {"sword": TIERS, "bow": TIERS, "staff": TIERS}
    for family, count in copies.items():
        base, item, _ = GEAR[family]
        entries = [
            {"threshold": base + tier, "model": {"type": "minecraft:model",
                                                 "model": f"craftybonk:item/{family}_{tier + 1}"}}
            for tier in range(count)
        ]
        write_json(definitions / f"{item}.json", {
            "model": {
                "type": "minecraft:range_dispatch",
                "property": "minecraft:custom_model_data",
                "index": 0,
                "entries": entries,
                "fallback": {"type": "minecraft:model", "model": f"minecraft:item/{item}"},
            }
        })

    card_entries = [
        {"threshold": 4001 + index, "model": {"type": "minecraft:model",
                                              "model": f"craftybonk:item/card_{index + 1}"}}
        for index in range(16)
    ]
    write_json(definitions / "paper.json", {
        "model": {
            "type": "minecraft:range_dispatch",
            "property": "minecraft:custom_model_data",
            "index": 0,
            "entries": card_entries,
            "fallback": {"type": "minecraft:model", "model": "minecraft:item/paper"},
        }
    })

    # Pack icon: the legendary staff.
    icon = draw_staff(4).resize((64, 64), Image.NEAREST)
    write_png(PACK / "pack.png", icon)

    DIST.mkdir(parents=True, exist_ok=True)
    target = DIST / "CraftyBonk-ResourcePack.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(PACK.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(PACK).as_posix())
    return target


def main() -> None:
    target = build()
    digest = hashlib.sha1(target.read_bytes()).hexdigest()
    print(f"Built {target} ({target.stat().st_size} bytes)")
    print(f"SHA-1 {digest}")


if __name__ == "__main__":
    main()
