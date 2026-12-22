# AlpineAtlas 0.8.0

Paper 26.3 terrain and structures plugin. Its custom world-generation data pack is bundled in the plugin JAR.

## Download

- [Release 0.8.0 - AlpineAtlas-0.8.0.jar](https://github.com/dgdghdfh/AlpineAtlas/releases/download/0.8.0/AlpineAtlas-0.8.0.jar) (981 KB)

## Repository layout

| Path | Contents |
| --- | --- |
| `src/main/java/dev/alpineatlas/` | The plugin: bootstrap, blueprint reader, structure populator, building index. |
| `src/main/resources/blueprints.bin` | Packed voxel blueprints for all 24 structures (binary format v2). |
| `src/main/resources/worldgen_pack/` | The bundled `AlpineAtlas/worldgen` data pack (elevation, biomes, dimension type). |
| `blender/` | The Blender source that designs the blueprints, plus the exported design JSON. |
| `tools/` | Terrain relief builder and the elevation-tile fetcher. |
| `docs/` | Terrain elevation preview and the structure overview render. |


## Repository layout

- [Release 0.8.0 - AlpineAtlas-0.8.0.jar](https://github.com/dgdghdfh/AlpineAtlas/releases/download/0.8.0/AlpineAtlas-0.8.0.jar) (981 KB)

## Repository layout

| Path | Contents |
| --- | --- |
| src/main/java/dev/alpineatlas/ | The plugin: bootstrap, blueprint reader, structure populator, building index. |
| src/main/resources/blueprints.bin | Packed voxel blueprints for all 24 structures (binary format v2). |
| src/main/resources/worldgen_pack/ | The bundled AlpineAtlas/worldgen data pack (elevation, biomes, dimension type). |
| lender/ | The Blender source that designs the blueprints, plus the exported design JSON. |
| 	ools/ | Terrain relief builder and the elevation-tile fetcher. |
| docs/ | Terrain elevation preview and the structure overview render. |

## 0.8.0 changes

- **Foundations now follow the slope.** All 24 blueprints are rebuilt against a south-low/north-high terrain reference: plinths and wall bases gain stone skirts that reach down to the slope instead of hanging in the air, and ground above the building is filled in. Ground paving is re-seated column by column to the slope.
- **Entrance steps follow the terrain.** For each design, the paving inside the entrance corridor (3 blocks wide, from the first step to the south edge) is lowered to a sloped profile; the lowest step of every column is recorded as a "dynamic step" column (319 in total, 0–28 per design). At placement time the plugin reads the actual surface height of that column and seats the stair there, so each site gets its own step count and run. `Blueprints.java` binary format is now v2 (stores the dynamic step columns); `RegionalStructurePopulator.placeStructure` first places the static blocks (filling foundation up to the surface and trimming terrain above the roof), then seats the step columns on the terrain. Site-slope and foundation-depth limits are unchanged.
- **Blueprint data.** The 24 blueprints total 23,583 blocks (12,446 in v3), declared radii 4–6 blocks, height limit 96; all 127 palette block states validate against Paper.
- **Preview renders.** The Blender scene is now a south-low/north-high grass slope so the previews show the step-run and skirt behaviour directly.

## 0.7.0 changes

- **All 24 blueprints rebuilt larger and more realistic.** The 24 structures now total 12,446 blocks (up from 7,031), declared radii are 4–6 blocks (previously 3–5), and the tallest building is 33 blocks (the lighthouse; pagoda 25, windmill 28, lookout 22). Dwellings gained a half-timbered upper storey, balconies, porches, chimneys and proper window frames; towers, pagodas and gates gained masonry bases, balustrades and multi-tier roofs; the ruined bridge was widened to 7 blocks with a collapsed section, ragged parapets and natural banks.
- The placement code (`Blueprints.java`, `RegionalStructurePopulator.java`, `BuildingIndex.java`) is unchanged; only `blueprints.bin` was re-exported from the updated Blender blueprints and repacked into the JAR.

## 0.6.0 changes

- **All 24 structures now come from Blender-designed voxel blueprints.** Buildings are placed block by block from the bundled `blueprints.bin` (exported from the 24 designs in the `blender/` folder of this repo, 7031 blocks in total), adding roof crests and upturned eaves, window frames and flower boxes, lanterns and banners, and matching ground paving and paths. A blueprint's y=0 layer is its ground layer and sits directly on the prepared foundation. Site selection, foundation clearing, the supply chest and the building index are unchanged.
- The old procedural builders (`buildStructure` and its 24 generators) were removed. Each structure kind now has one fixed blueprint instead of six size variations, and the site radius comes from the blueprint's `radiusX/radiusZ` (3–5 blocks). Biome styles still choose the foundation material and the name suffix, but no longer change the structure's own blocks.

## 0.5.2 changes

- **Per-world data pack checks.** Instead of checking only the server-wide pack state, each Overworld reads the `DataPacks.Enabled` list from its own `level.dat`. Structures are registered only in worlds where `AlpineAtlas/worldgen` is actually enabled. Worlds without the pack are skipped, with a note in the log and in `/atlas`.
- **Building records now live with the save.** The index moves from `plugins/AlpineAtlas/buildings/<UUID>.tsv` to `alpineatlas-buildings.tsv` inside the world folder (on Paper 26.3 the Overworld path is `world/dimensions/minecraft/overworld/alpineatlas-buildings.tsv`), so backups and world moves carry it along. Legacy records are moved automatically the first time the plugin loads; new records are flushed every 30 seconds and on shutdown or world unload, so a crash can lose at most the last ~30 seconds of records.
- **Configurable record cap.** `buildings.max-entries` defaults to 100000 (values below 1024 are treated as 1024). When the cap is exceeded, the oldest records are dropped first; the limit is no longer fixed at 4096.
- **Version-independent heightmap handling.** Site checks treat the heightmap value as the top block and scan downward to find the natural surface; servers where the heightmap returns the first free position also resolve to the correct ground. Water columns are still recognised when the surface lies below the water level.
- **Optional waterfront sites.** New `structures.allow-waterfront` (default `false`, so water and ice are still skipped) and `structures.waterfront-max-depth` (default 4, range 1–16). When enabled, sites may sit on ice or shallow water: ice counts as ground, shallow water columns are filled from the lake bed up to the foundation, and water deeper than the configured limit is still skipped.
- **Chest and record consistency.** A building only increments the `built` count and is only recorded after its loot chest is actually placed. When the block above the chest is blocked, the plugin first tries to clear it, so records no longer point at buildings without chests.
- **Separate permissions.** `/atlas` status remains open to everyone; `/atlas locate` requires `alpineatlas.locate`, and `/atlas terrain` requires `alpineatlas.terrain` (granted to OPs by default). The terrain subcommand no longer depends on the locate permission check.
- **Config version 3.** Loading an older configuration adds the new waterfront and record-cap options and saves them.

## 0.5.1 changes

- Fixed the site density formula: each grid cell is first accepted with probability “cell area / denominator”, then a random position is picked inside the cell, so every `chance-denominator` (1–4096) gives an exact 1/d density.
- Rewrote the declared radii to match the widest block of all 24 layouts (eaves, windmill blades, balconies, and the varying market orientations). Site centres must keep “centre ± (radius + 1)” inside their chunk, so builds no longer write into neighbouring chunks; roof edges, the foundation ring, and the supply chest are covered by the slope checks and foundation trimming.
- `ground()` now uses a dedicated sentinel for unscanned columns instead of treating them as ground at y=0.
- Fixed small placement flaws on the stone archway accents, the shrine pedestal and campfire, and the cairn's bottom-layer support.

## Structures

By default, the plugin tries one site per approximately 12 new chunks. The final count is lower because it skips unsuitable terrain. The default bundled rate is 12; upgrades migrate the previous bundled defaults of 96 or 25 to 12 while preserving other configured values.

```yaml
structures:
  # One site attempt per this many new chunks, 1 to 4096; density is exactly 1/d
  chance-denominator: 12
  # Allow sites on ice or shallow water
  allow-waterfront: false
  # Maximum depth of a water column that can be filled, 1 to 16
  waterfront-max-depth: 4
buildings:
  # Maximum building records kept per world, at least 1024
  max-entries: 100000
```

Edit `plugins/AlpineAtlas/config.yml` and restart the server to apply changes to chunks generated afterwards.

## Installation

1. Back up the server before changing world generation or world height.
2. Copy `AlpineAtlas-0.8.0.jar` into the server's `plugins` folder.
3. Add `AlpineAtlas/worldgen` to `initial-enabled-packs` in `server.properties`. Preserve any packs already listed.

   ```properties
   initial-enabled-packs=vanilla,AlpineAtlas/worldgen
   ```

4. Start Paper 26.3 and create a new world. Confirm the pack with `/datapack list enabled`, then check `/atlas`.

The pack must be enabled before the world is first created. Paper automatically enables newly discovered plugin-provided data packs for new worlds and records them in that world's `level.dat`; to keep a new world from enabling it, add `AlpineAtlas/worldgen` to `initial-disabled-packs` in `server.properties`. The plugin follows the actual enabled list recorded in each world's `level.dat`.

The pack sets the Overworld range to Y=-64 through Y=1983 and sea level to Y=95. Existing chunks are not regenerated. Use `/atlas terrain` to see and visit the new elevation areas in unexplored chunks.

## Terrain preview

This is a local preview of the generated elevation field, not an in-game screenshot. Its colors illustrate elevation bands and the placements of the real-terrain samples.

![AlpineAtlas terrain elevation preview](docs/terrain-overview.png)

## Structures

All 24 structures, rendered from the Blender blueprints that ship in the plugin:

![AlpineAtlas structures overview](docs/buildings-overview.png)

## Ores, biomes, and performance

- **Ores and underground.** The plugin does not change vanilla ore settings or ore placed features. Caves, ore veins, and aquifers still use the vanilla `minecraft:overworld` settings. The surface rule supplies rock above Y=320 on exposed land and snow above Y=700, then defers other locations to vanilla rules. Because the dimension extends to Y=1983, vanilla ores do not automatically reach the new upper elevations.
- **Biomes remain vanilla.** `erosion`, `vegetation`, and similar fields still reference `minecraft:overworld/*`, and biomes are selected by vanilla `multi_noise`. Temperature is vanilla temperature plus altitude cooling (from 0 at Y=170 down to -1.28 at Y=1280). High elevations are therefore systematically colder, with more snowy plains, frozen peaks, and bare rock.
- **World height.** The 2,048-block range (128 sections), sea level 95, and cloud height 650 all raise chunk generation, lighting, storage, memory, and pre-generation costs. Check a small area with a standard chunk pregenerator before opening a large server area.
- **Terrain evaluation.** `terrain_relief` chains 14 real landforms (8 referenced directly and 6 through `terrain_relief_base`) with no duplicates. Each terrain density sample evaluates about 14 landform splines, and biome splines (`biome_continents`, `biome_ridges`, `surface_level`, etc.) evaluate them again during biome sampling. The 14 `earth/*.json` files total about 6 MB (Everest and Fuji have about 14,000 sample points each) and are loaded at startup.
- **Version compatibility.** Built for Paper 26.3 only: `api-version: '26.3'`, `pack_format` 121, and 26.3 density-function types. The project was downgraded from 26.4.1 and verified on 26.3; 26.4.x and newer are untested, so retest before upgrading the server.
- **Data pack scope.** It overrides only the Overworld dimension; the Nether and End are unaffected. Only chunks generated after enabling the pack use the new terrain, so borders with existing vanilla terrain will be abrupt. The pack ID is `AlpineAtlas/worldgen` and depends on the plugin name staying `AlpineAtlas`; renaming the plugin breaks the `server.properties` entry and existing worlds' enabled-pack records.

## Operations and migration

- **Building records** are stored inside the world folder (on Paper 26.3 the Overworld file is `world/dimensions/minecraft/overworld/alpineatlas-buildings.tsv`) and travel with the save. Legacy `plugins/AlpineAtlas/buildings/<UUID>.tsv` files are moved the first time their world loads; if the move fails, the old path stays in use and a warning is logged.
- `/atlas locate` searches only the current world's records (up to `buildings.max-entries`, with the oldest dropped beyond the cap). “Nearest” means the closest among retained entries, not buildings whose records were evicted.
- Configurations are migrated to config-version 3; editing `config.yml` while the server is running can be overwritten on the next save, so stop the server first.
- Known limits: foundation trimming reaches only `floor + 24`, so canopies higher than 24 blocks can leave floating leaves; vegetation cleanup removes any non-solid block whose name does not contain “RAIL”, which can clear torches, signs, and vines (only during new chunk generation); water and ice sites remain skipped by default until `allow-waterfront` is enabled.

## Verification

Smoke tests on Paper 26.3 (build 277) with the new build:

- A new world with `AlpineAtlas/worldgen` enabled: the plugin registered structures, `/datapack list enabled` showed the pack, and `/atlas`, `/atlas terrain`, and `/atlas locate` produced their output. After generating 144 new chunks, 17 supply chests were found; 11 carried the plugin tag and stocked loot, and 0 had blocked tops. Records were written to `alpineatlas-buildings.tsv` inside the world folder.
- A new world with the pack explicitly disabled through `initial-disabled-packs`: the plugin detected that the world lacked the pack, skipped structure registration, and `/atlas` reported the actual height Y=-64 to 319 and sea level 63. No structure populator was registered.
- Slope-aware placement (0.8.0), two fresh worlds with different seeds. Seed 20261224: 27 buildings placed, 28 tagged and stocked supply chests, 0 blocked. Seed 777333111: 17 buildings placed, 17 tagged and stocked supply chests, 0 blocked.
- Block-by-block comparison of the placed structures against the blueprints: 38,198 blocks matched with 1 mismatch on seed 20261224, and 28,131 matched with 2 mismatches on seed 777333111. Every mismatch is a single block where the blueprint expects `minecraft:stone` but the world holds a natural `minecraft:granite` or `minecraft:dirt` block — under 0.01 percent of all placed blocks.

## Build

The project uses JDK 25 and Paper API `26.3.build.277-stable`. Build with Gradle 9.9.1 or newer.

```shell
gradle build
```

The output is `build/libs/AlpineAtlas-0.8.0.jar`.

See [terrain data, attribution, and regeneration steps](TERRAIN_DATA.md) for details on the elevation samples.
