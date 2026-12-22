package dev.alpineatlas;

import org.bukkit.HeightMap;
import org.bukkit.NamespacedKey;
import org.bukkit.persistence.PersistentDataType;
import java.util.concurrent.atomic.LongAdder;
import org.bukkit.Material;
import org.bukkit.block.BlockState;
import org.bukkit.block.Chest;
import org.bukkit.generator.BlockPopulator;
import org.bukkit.generator.LimitedRegion;
import org.bukkit.generator.WorldInfo;
import org.bukkit.inventory.ItemStack;

import java.util.Arrays;
import java.util.List;
import java.util.Random;

/**
 * Creates seed-based structures only while a new chunk is generated.
 * All mutable generation state is local. Counters and the bounded location index are thread-safe.
 */
public final class RegionalStructurePopulator extends BlockPopulator {
    private static final Style[] STYLES = {
            new Style("China", Material.STRIPPED_SPRUCE_WOOD, Material.SPRUCE_PLANKS, Material.POLISHED_DEEPSLATE,
                    Material.RED_TERRACOTTA, Material.LANTERN),
            new Style("Japan", Material.STRIPPED_CHERRY_WOOD, Material.CHERRY_PLANKS, Material.DEEPSLATE_TILES,
                    Material.RED_TERRACOTTA, Material.LANTERN),
            new Style("Nepal", Material.STONE_BRICKS, Material.SPRUCE_PLANKS, Material.COBBLESTONE,
                    Material.SNOW_BLOCK, Material.LANTERN),
            new Style("Switzerland", Material.STRIPPED_SPRUCE_LOG, Material.SPRUCE_PLANKS, Material.STONE_BRICKS,
                    Material.DARK_OAK_PLANKS, Material.LANTERN),
            new Style("Norway", Material.DARK_OAK_LOG, Material.SPRUCE_PLANKS, Material.TUFF_BRICKS,
                    Material.DEEPSLATE_TILES, Material.LANTERN),
            new Style("Scotland", Material.SPRUCE_LOG, Material.OAK_PLANKS, Material.COBBLESTONE,
                    Material.MOSSY_COBBLESTONE, Material.TORCH),
            new Style("France", Material.DARK_OAK_LOG, Material.BIRCH_PLANKS, Material.STONE_BRICKS,
                    Material.BRICKS, Material.LANTERN),
            new Style("Italy", Material.STRIPPED_DARK_OAK_WOOD, Material.ACACIA_PLANKS, Material.SMOOTH_SANDSTONE,
                    Material.TERRACOTTA, Material.LANTERN),
            new Style("Greece", Material.STRIPPED_BIRCH_LOG, Material.BIRCH_PLANKS, Material.QUARTZ_BLOCK,
                    Material.BLUE_TERRACOTTA, Material.SEA_LANTERN),
            new Style("Morocco", Material.MANGROVE_LOG, Material.MANGROVE_PLANKS, Material.MUD_BRICKS,
                    Material.ORANGE_TERRACOTTA, Material.LANTERN),
            new Style("Egypt", Material.CUT_SANDSTONE, Material.SANDSTONE, Material.CHISELED_SANDSTONE,
                    Material.YELLOW_TERRACOTTA, Material.LANTERN),
            new Style("Arabia", Material.ACACIA_LOG, Material.ACACIA_PLANKS, Material.SANDSTONE,
                    Material.RED_SANDSTONE, Material.LANTERN),
            new Style("Mongolia", Material.STRIPPED_BIRCH_LOG, Material.BIRCH_PLANKS, Material.MUD_BRICKS,
                    Material.BROWN_TERRACOTTA, Material.LANTERN),
            new Style("India", Material.JUNGLE_LOG, Material.JUNGLE_PLANKS, Material.SANDSTONE,
                    Material.ORANGE_TERRACOTTA, Material.LANTERN),
            new Style("Thailand", Material.JUNGLE_LOG, Material.BAMBOO_PLANKS, Material.SANDSTONE,
                    Material.RED_TERRACOTTA, Material.LANTERN),
            new Style("Indonesia", Material.JUNGLE_LOG, Material.BAMBOO_MOSAIC, Material.MUD_BRICKS,
                    Material.MOSSY_COBBLESTONE, Material.SEA_LANTERN),
            new Style("Kenya", Material.ACACIA_LOG, Material.ACACIA_PLANKS, Material.MUD_BRICKS,
                    Material.ORANGE_TERRACOTTA, Material.LANTERN),
            new Style("Mexico", Material.JUNGLE_LOG, Material.ACACIA_PLANKS, Material.RED_SANDSTONE,
                    Material.RED_TERRACOTTA, Material.LANTERN),
            new Style("Peru", Material.STRIPPED_SPRUCE_LOG, Material.SPRUCE_PLANKS, Material.STONE_BRICKS,
                    Material.CALCITE, Material.LANTERN),
            new Style("Pacific Islands", Material.MANGROVE_LOG, Material.BAMBOO_PLANKS,
                    Material.PRISMARINE_BRICKS, Material.DARK_PRISMARINE, Material.SEA_LANTERN),
            new Style("Canada", Material.SPRUCE_LOG, Material.SPRUCE_PLANKS, Material.STONE_BRICKS,
                    Material.MOSSY_COBBLESTONE, Material.LANTERN),
            new Style("United States", Material.OAK_LOG, Material.OAK_PLANKS, Material.COBBLESTONE,
                    Material.BRICKS, Material.LANTERN),
            new Style("Korea", Material.DARK_OAK_LOG, Material.SPRUCE_PLANKS, Material.POLISHED_BLACKSTONE_BRICKS,
                    Material.RED_TERRACOTTA, Material.LANTERN),
            new Style("Turkey", Material.STRIPPED_MANGROVE_LOG, Material.BIRCH_PLANKS, Material.CUT_SANDSTONE,
                    Material.BLUE_TERRACOTTA, Material.LANTERN)
    };

    private static final List<Material> COMMON_LOOT = List.of(
            Material.BREAD, Material.COOKED_BEEF, Material.BAKED_POTATO, Material.TORCH,
            Material.COAL, Material.IRON_INGOT, Material.ARROW, Material.COMPASS,
            Material.GOLD_INGOT, Material.EMERALD, Material.GOLDEN_CARROT, Material.DIAMOND
    );
    private static final List<Material> FARM_LOOT = List.of(
            Material.BREAD, Material.COOKED_BEEF, Material.BAKED_POTATO, Material.WHEAT,
            Material.CARROT, Material.POTATO, Material.BEETROOT, Material.HAY_BLOCK,
            Material.LEATHER, Material.TORCH, Material.COAL
    );
    private static final List<Material> TRAVEL_LOOT = List.of(
            Material.BREAD, Material.COOKED_BEEF, Material.TORCH, Material.COAL,
            Material.IRON_INGOT, Material.ARROW, Material.COMPASS, Material.MAP,
            Material.LEATHER, Material.GOLD_INGOT
    );
    private static final List<Material> RELIC_LOOT = List.of(
            Material.GOLD_INGOT, Material.EMERALD, Material.IRON_INGOT,
            Material.GOLDEN_CARROT, Material.DIAMOND, Material.LAPIS_LAZULI,
            Material.COMPASS, Material.BREAD
    );

    private static final String[] FORMS = {
            "山村民居", "敞厅", "圆塔", "凉亭", "石墙遗址", "山门", "商队客栈", "水井",
            "瞭望台", "祭坛", "驿站", "路亭", "三角木屋", "风车", "灯塔", "宝塔",
            "石拱门", "集市", "果园", "马厩", "阶梯金字塔", "阳台住宅", "石冢", "断桥"
    };
    static final NamespacedKey BUILDING = new NamespacedKey("alpineatlas", "building");
    private static final int INVALID = Integer.MIN_VALUE;
    private static final int UNKNOWN = Integer.MAX_VALUE;
    // A cached column stores the solid ground Y in the low 16 bits and the walkable surface Y in
    // the high 16 bits. They differ only for shallow water, where the surface is the top water
    // block and the ground is the lake or river bed. Offsetting keeps the packed value positive.
    private static final int HEIGHT_OFFSET = 64;
    // Chunk-local candidate centres. The blueprints reach z = +7 (entrance steps follow the
    // terrain) and the supply stand sits just beyond them at x + 2, z + 8, so every structure
    // and its chest still fits inside one chunk.
    private static final int[] X = {7, 9, 6, 8};
    private static final int[] Z = {7, 8, 6, 9};
    private final int chanceDenominator;
    private final int spacing;
    private final BuildingIndex index;
    private final boolean allowWaterfront;
    private final int waterDepth;
    final LongAdder visited = new LongAdder();
    final LongAdder attempts = new LongAdder();
    final LongAdder built = new LongAdder();
    final LongAdder stocked = new LongAdder();

    RegionalStructurePopulator(final int denominator, final BuildingIndex index,
                               final boolean allowWaterfront, final int waterDepth) {
        this.chanceDenominator = Math.clamp(denominator, 1, 4096);
        this.spacing = (int) Math.sqrt(this.chanceDenominator);
        this.index = index;
        this.allowWaterfront = allowWaterfront;
        this.waterDepth = Math.clamp(waterDepth, 1, 16);
    }

    int denominator() {
        return chanceDenominator;
    }

    private static int packHeight(final int groundY, final int surfaceY) {
        return ((surfaceY + HEIGHT_OFFSET) << 16) | ((groundY + HEIGHT_OFFSET) & 0xffff);
    }

    private static int groundOf(final int packed) {
        return (packed & 0xffff) - HEIGHT_OFFSET;
    }

    private static int surfaceOf(final int packed) {
        return (packed >>> 16) - HEIGHT_OFFSET;
    }

    // One jittered candidate per grid cell. The RNG belongs to the cell, so populator order and
    // chunk scheduling cannot move a site. Every chunk has exactly a 1/chanceDenominator chance to
    // receive a candidate, independent of how many cells the chosen denominator spans.
    private Random candidate(long seed, int x, int z) {
        final int cell = Math.max(1, spacing);
        final int gx = Math.floorDiv(x, cell);
        final int gz = Math.floorDiv(z, cell);
        final long bits = seed ^ (gx * 341873128712L + gz * 132897987541L) ^ 0x5968df27ac5b39L;
        final Random random = new Random(bits ^ (bits >>> 27));
        // Accept a cell with probability (cell * cell) / denominator, then take its single
        // jittered point: each chunk keeps the exact 1/denominator density.
        if (random.nextInt(chanceDenominator) >= cell * cell) return null;
        final int innerX = Math.floorMod(x, cell);
        final int innerZ = Math.floorMod(z, cell);
        return innerX == random.nextInt(cell) && innerZ == random.nextInt(cell) ? random : null;
    }

    @Override
    public void populate(final WorldInfo world, final Random ignored, final int chunkX, final int chunkZ,
                         final LimitedRegion region) {
        visited.increment();
        final Random random = candidate(world.getSeed(), chunkX, chunkZ);
        if (random == null) return;
        attempts.increment();
        final int kind = random.nextInt(FORMS.length);
        final Blueprints.Design blueprint = Blueprints.design(kind);
        final int radiusX = blueprint.radiusX();
        final int radiusZ = blueprint.radiusZ();
        Site site = findSite(region, world, chunkX, chunkZ, radiusX, radiusZ, random);
        if (site == null) return;
        int cx = site.x(), cz = site.z(), y = site.floor() + 1;
        final String biome = region.getBiome(cx, site.floor(), cz).getKey().value();
        final Style style = STYLES[chooseStyle(biome, random)];
        placeStructure(region, site, blueprint, radiusX, radiusZ, style.foundation());

        // The supply stand is inside the same chunk, just beyond the blueprints' z extent.
        int x = cx + 2, z = cz + 8;
        int stand = site.supply();
        trim(region, x, stand + 1, stand + 4, z);
        region.setType(x, stand, z, style.foundation());
        String name = FORMS[kind] + " · " + style.name();
        built.increment();
        // Only expose and count a building when its chest was actually placed, so /atlas locate
        // never reports coordinates of a missing or blocked chest.
        if (placeLoot(region, random, x, stand + 1, z, kind, name)) {
            stocked.increment();
            index.record(new BuildingIndex.Entry(cx, y, cz, stand + 1, name));
        }
    }

    private Site findSite(LimitedRegion region, WorldInfo info, int chunkX, int chunkZ,
                          int rx, int rz, Random random) {
        int min = info.getMinHeight() + 5, max = info.getMaxHeight() - 36;
        final int first = random.nextInt(X.length);
        // A 16x16 local cache is discarded before populate returns. UNKNOWN denotes an untouched slot.
        final int[] heights = new int[256];
        Arrays.fill(heights, UNKNOWN);
        // The blueprint reaches exactly +-rx/+-rz and the supply stand sits at x + 2, z + 8;
        // a site never writes past its own chunk, so every candidate centre must leave that
        // margin inside the chunk.
        final int x0 = chunkX << 4, x1 = (chunkX << 4) + 15;
        final int z0 = chunkZ << 4, z1 = (chunkZ << 4) + 15;
        for (int i = 0; i < X.length; i++) {
            final int n = (i + first) % X.length;
            final int x = (chunkX << 4) + X[n], z = (chunkZ << 4) + Z[n];
            if (x < x0 + rx || x > x1 - rx || x + 2 > x1
                    || z < z0 + rz || z > z1 - rz || z + 8 > z1) {
                continue;
            }
            int centerPacked = ground(region, heights, min, max, x, z);
            if (centerPacked == INVALID) continue;
            int supplyPacked = ground(region, heights, min, max, x + 2, z + 8);
            // The supply stand is a single foundation block, so keep it on dry, solid ground.
            if (supplyPacked == INVALID || groundOf(supplyPacked) != surfaceOf(supplyPacked)) continue;
            int center = surfaceOf(centerPacked);
            int supply = surfaceOf(supplyPacked);
            if (Math.abs(supply - center) > 7) continue;
            int low = center, high = center, waterHigh = Integer.MIN_VALUE;
            boolean good = true;
            for (int dx = -rx; dx <= rx && good; dx++) {
                for (int dz = -rz; dz <= rz; dz++) {
                    int h = ground(region, heights, min, max, x + dx, z + dz);
                    if (h == INVALID) { good = false; break; }
                    int groundY = groundOf(h), surface = surfaceOf(h);
                    low = Math.min(low, surface);
                    high = Math.max(high, surface);
                    if (groundY < surface) waterHigh = Math.max(waterHigh, surface);
                    if (high - low > 7) { good = false; break; }
                }
            }
            if (good) {
                int floor = Math.max(center, high - 2);
                if (waterHigh != Integer.MIN_VALUE) floor = Math.max(floor, waterHigh);
                if (floor - low <= 7 && Math.abs(supply - floor) <= 7)
                    return new Site(x, z, floor, supply, heights);
            }
        }
        return null;
    }

    private static int slot(int x, int z) {
        return (z & 15) * 16 + (x & 15);
    }

    private int ground(LimitedRegion region, int[] cache, int min, int max, int x, int z) {
        int i = slot(x, z);
        if (cache[i] != UNKNOWN) return cache[i];
        int h = region.getHighestBlockYAt(x, z, HeightMap.MOTION_BLOCKING_NO_LEAVES);
        if (h <= min || h > max) return cache[i] = INVALID;
        // Server builds disagree on whether the heightmap returns the top block or the first free
        // block above it, so begin two blocks higher and let the downward scan find the surface.
        int top = Math.min(max, h + 2);
        for (int y = top; y >= Math.max(min, h - 13); y--) {
            Material t = region.getType(x, y, z);
            if (natural(t)) return cache[i] = packHeight(y, y);
            if (allowWaterfront) {
                if (isIce(t)) return cache[i] = packHeight(y, y);
                if (t == Material.WATER) {
                    // A shallow water column is buildable: fill the water with the foundation and
                    // use the top water block as the surface for slope and floor calculations.
                    int lowest = Math.max(min, y - waterDepth);
                    for (int bed = y - 1; bed >= lowest; bed--) {
                        Material under = region.getType(x, bed, z);
                        if (under == Material.WATER) continue;
                        if (natural(under) || isIce(under)) return cache[i] = packHeight(bed, y);
                        break;
                    }
                    return cache[i] = INVALID;
                }
            }
            if (!vegetation(t)) break;
        }
        return cache[i] = INVALID;
    }

    private static boolean isIce(final Material material) {
        return material == Material.ICE || material == Material.FROSTED_ICE
                || material == Material.PACKED_ICE || material == Material.BLUE_ICE;
    }

    private static boolean natural(Material t) {
        return switch (t) {
            case GRASS_BLOCK, DIRT, COARSE_DIRT, PODZOL, ROOTED_DIRT, MYCELIUM, MOSS_BLOCK,
                 PALE_MOSS_BLOCK, MUD, CLAY, GRAVEL, SAND, RED_SAND, SANDSTONE, RED_SANDSTONE,
                 STONE, GRANITE, DIORITE, ANDESITE, TUFF, CALCITE, SNOW_BLOCK,
                 TERRACOTTA, ORANGE_TERRACOTTA, BROWN_TERRACOTTA, YELLOW_TERRACOTTA,
                 LIGHT_GRAY_TERRACOTTA, WHITE_TERRACOTTA, RED_TERRACOTTA -> true;
            default -> false;
        };
    }

    private static boolean vegetation(Material t) {
        if (t.isAir()) return true;
        if (t == Material.WATER || t == Material.LAVA || t == Material.POWDER_SNOW) return false;
        String key = t.name();
        return key.endsWith("_LEAVES") || key.endsWith("_LOG") || key.endsWith("_STEM")
                || t == Material.BAMBOO || t == Material.SNOW || t == Material.CACTUS
                || t == Material.MUSHROOM_STEM || t == Material.BROWN_MUSHROOM_BLOCK
                || t == Material.RED_MUSHROOM_BLOCK || (!t.isSolid() && !key.contains("RAIL"));
    }

    private static void trim(LimitedRegion region, int x, int min, int max, int z) {
        for (int y = min; y <= max; y++) {
            Material t = region.getType(x,y,z);
            if (!t.isAir() && vegetation(t)) region.setType(x, y, z, Material.AIR);
        }
    }

    /**
     * Places the blueprint so that it nestles into the terrain instead of flattening the plot:
     * the apron (y=0) and the plinth (y&lt;0) sit on the ground where it is low, terrain that
     * rises above a grounded column is trimmed down to the blueprint top, and every entrance
     * stair cell is seated on the walkable surface of its own column so the approach follows
     * the real slope. Columns used only by roof eaves, sails or hanging decorations are left
     * untouched instead of cutting the terrain below them.
     */
    private void placeStructure(LimitedRegion region, Site site, Blueprints.Design design,
                                int rx, int rz, Material foundation) {
        final int cx = site.x(), cz = site.z(), floor = site.floor();
        final short[] bx = design.x(), by = design.y(), bz = design.z();
        final int width = rx * 2 + 1, depth = rz * 2 + 1;
        final int cells = width * depth;
        final int[] minY = new int[cells], maxY = new int[cells], count = new int[cells];
        final boolean[] isStep = new boolean[cells];
        final int[] stepBlock = new int[cells];
        Arrays.fill(minY, Integer.MAX_VALUE);
        Arrays.fill(maxY, Integer.MIN_VALUE);
        Arrays.fill(stepBlock, -1);
        for (int i = 0; i < design.stepX().length; i++) {
            isStep[cell(design.stepX()[i], design.stepZ()[i], rx, rz, width)] = true;
        }
        // Find the stair block of each entrance cell; it is dropped from the static set and
        // re-seated on the terrain surface. Every other block (eave stairs, lanterns, ...)
        // stays static, so columns that carry both a step and a roof eave are handled exactly.
        for (int i = 0; i < bx.length; i++) {
            final int idx = cell(bx[i], bz[i], rx, rz, width);
            if (isStep[idx] && stepBlock[idx] == -1 && by[i] <= 0
                    && Blueprints.block(design, i) instanceof org.bukkit.block.data.type.Stairs) {
                stepBlock[idx] = i;
                continue;
            }
            minY[idx] = Math.min(minY[idx], by[i]);
            maxY[idx] = Math.max(maxY[idx], by[i]);
            count[idx]++;
        }
        // First pass: adapt only the columns the blueprint actually touches.
        for (int dx = -rx; dx <= rx; dx++) {
            for (int dz = -rz; dz <= rz; dz++) {
                final int idx = cell(dx, dz, rx, rz, width);
                final int wx = cx + dx, wz = cz + dz;
                if (isStep[idx] && stepBlock[idx] >= 0) {
                    final int sy = surfaceOf(site.heights()[slot(wx, wz)]);
                    final int top = region.getHighestBlockYAt(wx, wz, HeightMap.WORLD_SURFACE);
                    if (top > sy) column(region, wx, sy + 1, wz, top, Material.AIR);
                    region.setBlockData(wx, sy, wz, Blueprints.block(design, stepBlock[idx]));
                    continue;
                }
                if (count[idx] == 0) continue;
                final int min = minY[idx], max = maxY[idx];
                if (min <= 0) {
                    // Grounded column: hang the plinth down to the natural ground (filling any
                    // gap under it) and trim terrain that rises above the blueprint top.
                    final int groundY = groundOf(site.heights()[slot(wx, wz)]);
                    final int bottom = floor + min;
                    if (groundY + 1 < bottom) column(region, wx, groundY + 1, wz, bottom - 1, foundation);
                    if (max >= 0) {
                        final int top = region.getHighestBlockYAt(wx, wz, HeightMap.WORLD_SURFACE);
                        final int maxWorld = floor + max;
                        if (top > maxWorld) column(region, wx, maxWorld + 1, wz, top, Material.AIR);
                    }
                }
            }
        }
        // Second pass: place every static block at its blueprint position.
        for (int i = 0; i < bx.length; i++) {
            final int idx = cell(bx[i], bz[i], rx, rz, width);
            if (isStep[idx] && stepBlock[idx] == i) continue;
            region.setBlockData(cx + bx[i], floor + by[i], cz + bz[i], Blueprints.block(design, i));
        }
    }

    private static int cell(final int dx, final int dz, final int rx, final int rz, final int width) {
        return (dz + rz) * width + (dx + rx);
    }

    private record Site(int x, int z, int floor, int supply, int[] heights) {}

    private static int chooseStyle(final String biome, final Random random) {
        final String key = biome.toLowerCase();
        if (key.contains("desert") || key.contains("badlands") || key.contains("savanna")) {
            return 9 + random.nextInt(4);
        }
        if (key.contains("jungle") || key.contains("mangrove") || key.contains("bamboo")) {
            return 13 + random.nextInt(5);
        }
        if (key.contains("ocean") || key.contains("beach") || key.contains("river")) {
            return 19;
        }
        if (key.contains("snow") || key.contains("frozen") || key.contains("grove")) {
            final int[] coldStyles = {2, 3, 4, 5, 20};
            return coldStyles[random.nextInt(coldStyles.length)];
        }
        return random.nextInt(STYLES.length);
    }

    private static boolean placeLoot(
            final LimitedRegion region, final Random random,
            final int chestX, final int chestY, final int chestZ, final int kind, final String name
    ) {
        region.setType(chestX, chestY, chestZ, Material.CHEST);
        final BlockState state = region.getBlockState(chestX, chestY, chestZ);
        if (!(state instanceof Chest chest)) return false;
        chest.getPersistentDataContainer().set(BUILDING, PersistentDataType.STRING, name);

        final List<Material> lootPool = switch (kind) {
            case 4, 9, 15, 20, 22 -> RELIC_LOOT;
            case 17, 18, 19 -> FARM_LOOT;
            case 6, 10, 11, 14, 16, 23 -> TRAVEL_LOOT;
            default -> COMMON_LOOT;
        };
        final int count = 2 + random.nextInt(4);
        for (int i = 0; i < count; i++) {
            final Material loot = lootPool.get(random.nextInt(lootPool.size()));
            final int amount = loot == Material.DIAMOND || loot == Material.EMERALD
                    ? 1 + random.nextInt(3)
                    : 2 + random.nextInt(7);
            chest.getSnapshotInventory().addItem(new ItemStack(loot, amount));
        }
        region.setBlockState(chestX, chestY, chestZ, chest);
        return true;
    }

    private static void column(
            final LimitedRegion region, final int x, final int y1, final int z, final int y2, final Material material
    ) {
        for (int y = y1; y <= y2; y++) {
            region.setType(x, y, z, material);
        }
    }

    private record Style(
            String name,
            Material logs,
            Material planks,
            Material foundation,
            Material roof,
            Material accent
    ) {
    }

}
