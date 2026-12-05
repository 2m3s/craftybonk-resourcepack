# CraftyBonk Resource Pack

Server resource pack for the CraftyBonk Paper server: custom weapon models (three named shapes per family, five rarity tiers each — 45 models) and the 16 level-up card icons.

- Target: Minecraft Java **26.2** (resource pack format 88)
- Download: `CraftyBonk-ResourcePack.zip` in this repository (served by GitHub Pages)
- SHA-1: `a19de63982e1ceda8b346cea6b2e0f7680d19082`

## Model ids

The id is `base + shape × 5 + tier`, where tier is 0 (common) to 4 (legendary) and shape is the named weapon line.

| Item | Base item | Model ids |
|---|---|---|
| Sword | `minecraft:netherite_sword` | 1001–1015 |
| Bow | `minecraft:bow` | 2001–2015 |
| Staff | `minecraft:blaze_rod` | 3001–3015 |
| Cards | `minecraft:paper` | 4001–4016 |

Sword shapes: Riftblade, Warden's Cleaver, Emberfang Saber. Bow shapes: Hunter's Bow, Thornshot, Frostdraw. Staff shapes: Apprentice Staff, Runestaff, Voidcaller.

The plugin tags its gear with these ids, and `assets/minecraft/items/*.json` routes them through `range_dispatch` on `minecraft:custom_model_data`, falling back to the vanilla model for anything else.

## Rebuilding

`build-resourcepack.py` regenerates every texture, model and item definition and the zip (needs Pillow). Regenerate the pack in the plugin repo, then replace the zip here and update the SHA-1 in the README and in the server config.

```bash
python build-resourcepack.py
```

## Using it on the server

In `plugins/CraftyBonk/config.yml`:

```yaml
resourcepack:
  enabled: true
  url: 'https://2m3s.github.io/craftybonk-resourcepack/CraftyBonk-ResourcePack.zip'
  sha1: 'a19de63982e1ceda8b346cea6b2e0f7680d19082'
  force: true
```

`force: true` makes clients download the pack before they can join. Without it, players who decline keep vanilla textures but the weapons still work.
