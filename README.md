# CraftyBonk Resource Pack

Server resource pack for the CraftyBonk Paper server: custom weapon models (sword, bow, staff in five rarity tiers) and the 16 level-up card icons.

- Target: Minecraft Java **26.2** (resource pack format 88)
- Download: `CraftyBonk-ResourcePack.zip` in this repository (served by GitHub Pages)
- SHA-1: `541d53d86586d549701f85f934698d4ac69f9c04`

## Model ids

| Item | Base item | Custom model data |
|---|---|---|
| Sword | `minecraft:netherite_sword` | 1001–1005 |
| Bow | `minecraft:bow` | 2001–2005 |
| Staff | `minecraft:blaze_rod` | 3001–3005 |
| Cards | `minecraft:paper` | 4001–4016 |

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
  sha1: '541d53d86586d549701f85f934698d4ac69f9c04'
  force: false
```

The pack is optional: players who decline it keep vanilla textures but the weapons still work.
