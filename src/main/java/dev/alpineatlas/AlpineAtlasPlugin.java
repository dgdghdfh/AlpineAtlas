package dev.alpineatlas;

import io.papermc.paper.datapack.Datapack;
import io.papermc.paper.plugin.lifecycle.event.types.LifecycleEvents;
import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.command.CommandSender;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;
import org.bukkit.event.world.WorldInitEvent;
import org.bukkit.event.world.WorldUnloadEvent;
import org.bukkit.plugin.java.JavaPlugin;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public final class AlpineAtlasPlugin extends JavaPlugin implements Listener {
    private record Generation(RegionalStructurePopulator populator, BuildingIndex index) {}
    private final Map<UUID, Generation> active = new ConcurrentHashMap<>();
    private String packId;
    private boolean packEnabled;
    private int frequency;
    private boolean allowWaterfront;
    private int waterDepth;
    private int maxBuildingEntries;

    @Override
    public void onEnable() {
        saveDefaultConfig();
        if (getConfig().getInt("config-version", 0) < 1) {
            // 96 was the previous bundled default. Preserve any clearly custom setting.
            if (getConfig().getInt("structures.chance-denominator", 96) == 96) {
                getConfig().set("structures.chance-denominator", 25);
            }
            getConfig().set("config-version", 1);
        }
        if (getConfig().getInt("config-version", 0) < 2) {
            // 25 was the former bundled default. Keep explicitly different frequencies.
            if (getConfig().getInt("structures.chance-denominator", 25) == 25) {
                getConfig().set("structures.chance-denominator", 12);
            }
            getConfig().set("config-version", 2);
            saveConfig();
        }
        if (getConfig().getInt("config-version", 0) < 3) {
            // Check only keys actually present in the user's file; plain contains() also sees bundled defaults.
            if (!getConfig().contains("structures.allow-waterfront", true)) {
                getConfig().set("structures.allow-waterfront", false);
            }
            if (!getConfig().contains("structures.waterfront-max-depth", true)) {
                getConfig().set("structures.waterfront-max-depth", 4);
            }
            if (!getConfig().contains("buildings.max-entries", true)) {
                getConfig().set("buildings.max-entries", 100000);
            }
            getConfig().set("config-version", 3);
            saveConfig();
        }
        frequency = Math.clamp(getConfig().getInt("structures.chance-denominator", 12), 1, 4096);
        allowWaterfront = getConfig().getBoolean("structures.allow-waterfront", false);
        waterDepth = Math.clamp(getConfig().getInt("structures.waterfront-max-depth", 4), 1, 16);
        maxBuildingEntries = Math.max(1024, getConfig().getInt("buildings.max-entries", 100000));
        packId = getPluginMeta().getName() + "/worldgen";
        Datapack pack = getServer().getDatapackManager().getPack(packId);
        packEnabled = pack != null && pack.isEnabled();
        getServer().getPluginManager().registerEvents(this, this);
        getLifecycleManager().registerEventHandler(LifecycleEvents.COMMANDS, event ->
                event.registrar().register("atlas", "地形和建筑统计、查找已生成的建筑、真实地貌坐标",
                        (stack, args) -> command(stack.getSender(), args)));
        getServer().getWorlds().forEach(this::configureWorld);
        // 600 ticks: a crash can lose at most the last ~30 seconds of new building records.
        getServer().getScheduler().runTaskTimerAsynchronously(this,
                () -> active.values().forEach(g -> g.index().flush()), 600L, 600L);
    }

    @Override
    public void onDisable() {
        for (World world : getServer().getWorlds()) detach(world);
    }

    @EventHandler
    public void onWorldInit(WorldInitEvent event) {
        configureWorld(event.getWorld());
    }

    @EventHandler(priority = org.bukkit.event.EventPriority.MONITOR, ignoreCancelled = true)
    public void onWorldUnload(WorldUnloadEvent event) {
        detach(event.getWorld());
    }

    private void detach(World world) {
        Generation g = active.remove(world.getUID());
        if (g != null) {
            world.getPopulators().remove(g.populator());
            g.index().flush();
        }
    }

    private void configureWorld(World world) {
        if (world.getEnvironment() != World.Environment.NORMAL
                || active.containsKey(world.getUID())) return;
        if (!packEnabledFor(world)) {
            getLogger().warning(world.getName() + " 的 level.dat 未启用 " + packId + "，未注册建筑。");
            return;
        }
        if (world.getMinHeight() != -64 || world.getMaxHeight() != 1984 || world.getSeaLevel() != 95) {
            getLogger().warning(world.getName() + " 与 AlpineAtlas 主世界高度或海平面不符，未启用建筑。");
            return;
        }
        Path indexFile = world.getWorldFolder().toPath().resolve("alpineatlas-buildings.tsv");
        Path legacy = getDataFolder().toPath().resolve("buildings").resolve(world.getUID() + ".tsv");
        if (Files.isRegularFile(legacy) && !Files.isRegularFile(indexFile)) {
            try {
                Files.move(legacy, indexFile);
            } catch (IOException ex) {
                getLogger().warning("无法迁移旧建筑记录 " + legacy + "，继续使用旧位置: " + ex.getMessage());
                indexFile = legacy;
            }
        }
        BuildingIndex index = new BuildingIndex(indexFile, getLogger(), maxBuildingEntries);
        var populator = new RegionalStructurePopulator(frequency, index, allowWaterfront, waterDepth);
        world.getPopulators().add(populator);
        active.put(world.getUID(), new Generation(populator, index));
        getLogger().info(world.getName() + " 已注册自然建筑，每约 " + frequency + " 个新区块尝试一次。");
    }

    /**
     * Datapacks are enabled per world; the server-wide manager only reports the default state.
     * Read the world's own level.dat so a world without the pack never receives structures (and a
     * world that has it keeps them even when it is not the current default for new worlds).
     */
    private boolean packEnabledFor(World world) {
        Path levelDat = world.getWorldFolder().toPath().resolve("level.dat");
        if (!Files.isRegularFile(levelDat)) {
            // A brand-new world may not have been saved yet; fall back to the server default.
            return packEnabled;
        }
        try {
            List<String> enabled = DatapackLookup.enabledPacks(levelDat);
            return enabled == null ? packEnabled : enabled.contains(packId);
        } catch (IOException ex) {
            getLogger().warning("无法读取 " + levelDat + " 的数据包列表，按全局设置处理: " + ex.getMessage());
            return packEnabled;
        }
    }

    private void command(CommandSender sender, String[] args) {
        World world = sender instanceof Player p ? p.getWorld() : getServer().getWorlds().stream()
                .filter(w -> active.containsKey(w.getUID())).findFirst()
                .orElseGet(() -> getServer().getWorlds().stream().findFirst().orElse(null));
        if (world == null) {
            sender.sendMessage("AlpineAtlas 尚未加载世界。");
            return;
        }
        Generation g = active.get(world.getUID());
        if (g == null) {
            sender.sendMessage("AlpineAtlas 未在 " + world.getName() + " 生成建筑。该世界的数据包"
                    + (packEnabledFor(world) ? "已启用" : "未启用") + "，实际高度 Y=" + world.getMinHeight()
                    + " 至 " + (world.getMaxHeight()-1) + "，海平面 " + world.getSeaLevel()
                    + "。请在启用 " + packId + " 的新主世界检查。");
            return;
        }
        if (args.length == 0 || args[0].equalsIgnoreCase("status")) {
            var p = g.populator();
            sender.sendMessage("AlpineAtlas " + getPluginMeta().getVersion() + " ｜ " + world.getName()
                    + " ｜ Y=-64…1983 ｜ 海平面 95 ｜ 每约 " + p.denominator() + " 个新区块尝试一次");
            sender.sendMessage("本次启动已处理 " + p.visited.sum() + " 个新区块，尝试 " + p.attempts.sum()
                    + "，建成 " + p.built.sum() + "，装箱 " + p.stocked.sum()
                    + "。已记录 " + g.index.size() + " 处建筑。");
            boolean locate = sender.hasPermission("alpineatlas.locate");
            boolean terrain = sender.hasPermission("alpineatlas.terrain");
            if (locate || terrain) {
                StringBuilder hint = new StringBuilder();
                if (locate) hint.append("/atlas locate 查询建筑");
                if (terrain) {
                    if (hint.length() > 0) hint.append(" ｜ ");
                    hint.append("/atlas terrain 查看真实地貌坐标");
                }
                sender.sendMessage(hint.toString());
            }
            return;
        }
        if (args[0].equalsIgnoreCase("terrain")) {
            if (!sender.hasPermission("alpineatlas.terrain")) {
                sender.sendMessage("需要权限 alpineatlas.terrain 才能查看真实地貌坐标。");
                return;
            }
            sender.sendMessage("14 处现实高程中心。传送命令格式 /tp @s X Y Z，东为 +X，南为 +Z。");
            sender.sendMessage("富士山 4200 850 -3800 ｜ 珠峰 10600 1900 2300");
            sender.sendMessage("大峡谷 -8900 560 1800 ｜ 优胜美地 -4600 700 -4000");
            sender.sendMessage("托斯卡纳 3200 260 2800 ｜ 莱茵河谷 -3200 175 2800");
            sender.sendMessage("阿尔卑斯 -14500 1080 -7500 ｜ 阿空加瓜 16500 1510 -9000");
            sender.sendMessage("乞力马扎罗 -19500 1300 -6500 ｜ 夏威夷火山 0 960 -20500");
            sender.sendMessage("桂林喀斯特 25000 220 -4000 ｜ 亚马逊盆地 -24500 150 1000");
            sender.sendMessage("乌鲁鲁 -18500 310 12500 ｜ 新西兰南阿尔卑斯 9500 880 21000");
            sender.sendMessage("这些位置仅影响新区块，建议在新世界内传送。");
            return;
        }
        if (args[0].equalsIgnoreCase("locate")) {
            if (!sender.hasPermission("alpineatlas.locate")) {
                sender.sendMessage("需要权限 alpineatlas.locate 才能查询建筑位置。");
                return;
            }
            Location origin = sender instanceof Player p ? p.getLocation() : world.getSpawnLocation();
            int x = origin.getBlockX(), z = origin.getBlockZ();
            BuildingIndex.Entry e = g.index.nearest(x, z);
            if (e == null) {
                sender.sendMessage("还没有建筑记录。请探索未生成的主世界陆地，再用 /atlas 查看尝试数和建成数。");
                return;
            }
            sender.sendMessage("最近记录的" + e.name() + " ｜ XYZ " + e.x() + " " + e.y() + " " + e.z()
                    + " ｜ 水平距离约 " + Math.round(Math.sqrt(e.distanceSquared(x,z))) + " 格");
            sender.sendMessage("补给箱生成位置 " + (e.x()+2) + " " + e.chestY() + " " + (e.z()+6)
                    + "。仅列出生成记录，建筑可能已被玩家改动。");
            return;
        }
        sender.sendMessage("用法 /atlas [status|locate|terrain]");
    }
}
