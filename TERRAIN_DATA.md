# Terrain data and attribution

AlpineAtlas 0.8.0 includes generalized, resampled Terrarium elevation samples for fourteen named real-world landforms. The underlying source data are distributed as Terrain Tiles. TileZen describes the [Terrarium encoding and source data](https://www.mapzen.com/blog/terrain-tile-service/). The generated density splines are bundled with the plugin, so the server needs no terrain-data network access.

## In-game locations

All coordinates below are plugin-world block coordinates. East increases X and south increases Z. These coordinates are custom placements and are not the original Earth coordinates.

| Feature | Game X/Z center | Source area center latitude/longitude |
| --- | --- | --- |
| Mount Fuji | `4200 / -3800` | `35.3606 / 138.7274` |
| Mount Everest | `10600 / 2300` | `27.9881 / 86.9250` |
| Grand Canyon | `-8900 / 1800` | `36.1040 / -112.0940` |
| Yosemite | `-4600 / -4000` | `37.7370 / -119.5900` |
| Tuscany | `3200 / 2800` | `43.0760 / 11.6180` |
| Rhine Valley | `-3200 / 2800` | `48.3660 / 7.6570` |
| Alps near Mont Blanc | `-14500 / -7500` | `45.8326 / 6.8653` |
| Aconcagua | `16500 / -9000` | `-32.6532 / -70.0109` |
| Kilimanjaro | `-19500 / -6500` | `-3.0674 / 37.3556` |
| Mauna Loa, Hawaii | `0 / -20500` | `19.4750 / -155.6080` |
| Guilin karst | `25000 / -4000` | `25.2736 / 110.2900` |
| Amazon Basin | `-24500 / 1000` | `-3.1190 / -60.0210` |
| Uluru | `-18500 / 12500` | `-25.3444 / 131.0369` |
| Southern Alps, New Zealand | `9500 / 21000` | `-43.5950 / 170.1400` |

Use `/atlas terrain` in game for the in-world centers.

## Sources and required attribution

The [TileZen attribution instructions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) identify the underlying sources and acknowledgements. Terrain Tiles draw on ArcticDEM, Australian Geoscience Australia, Austria's DGM, Canada's Open Government Licence, European Copernicus EU-DEM, NOAA ETOPO1, Mexico's INEGI, New Zealand LINZ, Norway's Kartverket, the UK Environment Agency, and USGS 3DEP, GMTED2010, and SRTM. The ArcticDEM imagery was supplied by DigitalGlobe and funded by U.S. National Science Foundation awards 1043681, 1559691, and 1542736. New Zealand data carry Crown copyright for LINZ and the New Zealand Government. USGS requests credit when its data are presented or redistributed. These source acknowledgements apply to the Terrain Tiles collection from which the included samples were prepared.

The samples in this project are transformed and resampled for block world generation. The plugin does not claim that these are original 5-metre-resolution source measurements. The horizontal source sampling is coarser and is interpolated to the game's 5-metre-per-block vertical scale.

## Regenerating the bundled splines

The source project includes a Windows PowerShell download script and `tools/BuildRelief.java`. To retrieve the same zoom-11 source coverage and rebuild the datapack splines from the project directory, use JDK 25:

```powershell
powershell.exe -ExecutionPolicy Bypass -File tools/FetchTerrainTiles.ps1 -OutputDirectory work/terrain-tiles
java tools/BuildRelief.java work/terrain-tiles src/main/resources/worldgen_pack/data/alpineatlas/worldgen/density_function/earth
gradle build
```

The generator JAR packages the generated splines, not the PNG source tiles. No tile download occurs on the game server.
