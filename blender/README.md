# Blender blueprint source

This folder holds the procedural voxel source for the 24 structures that ship inside
`src/main/resources/blueprints.bin`. The plugin never runs Blender at runtime — it only
reads the packed binary — so this folder is here for reproducibility and future edits.

## Layout

| Path | Contents |
| --- | --- |
| `scripts/` | The Blender Python modules that build the designs (`voxlib.py`, `bhelpers.py`, `buildings.py`, `scene.py`, …). |
| `blueprints/` | The exported design JSON files, one per structure (`00_cottage.json` … `23_ruined_bridge.json`). |

## Pipeline

1. **Build the designs.** Run Blender in background mode with `scripts/scene.py`; it builds
   every design, writes the JSON blueprints and renders the preview images:

   ```powershell
   blender -b --factory-startup --python scripts\scene.py -- --samples 32 --res 800x600 --out renders_v4
   ```

   Useful flags: `--only 0,15,19` renders a subset, `--no-render` only regenerates the
   blueprints, `--samples` / `--res` control quality.

2. **Check the designs.** `scripts/smoke_v2.py` verifies every design against the placement
   constraints (radius, height, no floating support blocks):

   ```powershell
   blender -b --factory-startup --python scripts\smoke_v2.py
   ```

   Expected output: `[SMOKE DONE] ok=24/24`.

3. **Pack the binary for the plugin.** The exporter turns the JSON designs into the packed
   `blueprints.bin` that the Java side reads (binary format v2, which also stores the
   dynamic entrance-step columns):

   ```powershell
   python scripts\export_java_blueprints.py
   ```

   It writes to `src/main/resources/blueprints.bin` in the plugin project.

4. **Rebuild the plugin.** `gradle build` (or the JDK 25 `javac` + `jar` commands used in
   the build workspace) produces `AlpineAtlas-<version>.jar`.

## Design conventions

- `y = 0` is the ground layer of a design; negative `y` is the plinth that reaches down to the
  natural terrain, positive `y` is the building above it.
- The entrance corridor is 3 blocks wide and runs to the south edge of the plot. Its lowest
  stair per column is stored in the `steps` list, and the plugin re-seats that stair on the
  real terrain surface, so the approach follows the actual slope of the site.
- Blocks carry their Minecraft block state (facing, half, type, …) so the Java side can
  place them directly with `BlockData`.
