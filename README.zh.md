# AlpineAtlas 0.8.0

面向 Paper 26.3 的高山世界生成插件，JAR 内置数据包，服务器无需另装模组。

## 下载

- [0.8.0 版 - AlpineAtlas-0.8.0.jar](https://github.com/dgdghdfh/AlpineAtlas/releases/download/0.8.0/AlpineAtlas-0.8.0.jar)（981 KB）

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| `src/main/java/dev/alpineatlas/` | 插件本体：引导、蓝本读取、结构生成、建筑索引。 |
| `src/main/resources/blueprints.bin` | 24 种建筑打包后的体素蓝本（二进制格式 v2）。 |
| `src/main/resources/worldgen_pack/` | 内置的 `AlpineAtlas/worldgen` 数据包（高程、生物群系、维度类型）。 |
| `blender/` | 设计这些蓝本的 Blender 源码，以及导出的设计 JSON。 |
| `tools/` | 地形起伏构建脚本与高程瓦片抓取脚本。 |
| `docs/` | 地形高程预览图与建筑总览渲染图。 |


## 仓库结构

- [0.8.0 版 - AlpineAtlas-0.8.0.jar](https://github.com/dgdghdfh/AlpineAtlas/releases/download/0.8.0/AlpineAtlas-0.8.0.jar)（981 KB）

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| src/main/java/dev/alpineatlas/ | 插件本体：引导、蓝本读取、结构生成、建筑索引。 |
| src/main/resources/blueprints.bin | 24 种建筑打包后的体素蓝本（二进制格式 v2）。 |
| src/main/resources/worldgen_pack/ | 内置的 AlpineAtlas/worldgen 数据包（高程、生物群系、维度类型）。 |
| lender/ | 设计这些蓝本的 Blender 源码，以及导出的设计 JSON。 |
| 	ools/ | 地形起伏构建脚本与高程瓦片抓取脚本。 |
| docs/ | 地形高程预览图与建筑总览渲染图。 |

## 0.8.0 改动

- **建筑地基贴合坡地。** 24 个蓝本生成时按南低北高的地形参考重排地基：台基与墙脚向下补出石质裙脚，地基不再悬空，坡地高处的基础会被填实。地基与铺装按所在列逐格贴合坡面。
- **入口台阶随地势。** 每个设计的入口走廊（3 格宽，从第一级台阶延伸到南侧边界）内的地面铺装按坡面削低；最低一级台阶单独记录为“随坡就位”的台阶列（共 319 格，单个蓝本 0–28 格），放置时由插件读取该列实际地表高度实时落位，不同地形得到不同级数与走势。`Blueprints.java` 的二进制格式升到 v2，增加每个设计的台阶列坐标；`RegionalStructurePopulator.placeStructure` 先放静态方块（地基按地表补齐、屋顶以上削平），再把台阶列落到地表。选址坡度、地基离地表上限等约束不变。
- **蓝本数据。** 24 个蓝本共 23,583 个方块（v3 为 12,446），占地半径 4–6 格，高度上限保持 96；`blueprints.bin` 127 种方块状态全部通过 Paper 校验。
- **预览渲染。** Blender 场景改为南低北高的草坡断面，预览里可直接看到台阶随坡地与基座贴坡的效果。

## 0.7.0 改动

- **24 个蓝本全部放大并写实化重做。** 24 种建筑合计 12,446 个方块（上一版 7,031 个），声明半径 4–6 格（上一版 3–5 格），最高建筑 33 格（灯塔；宝塔 25、风车 28、瞭望台 22）。民居加了半木结构二层、阳台、门廊、烟囱和完整窗框；塔、宝塔、山门加了台基、栏杆和多层屋檐；断桥加宽到 7 格，带断口、残缺栏杆和自然河岸。
- 放置代码（`Blueprints.java`、`RegionalStructurePopulator.java`、`BuildingIndex.java`）未改，只重新导出了 `blueprints.bin` 并重新打包进 JAR。

## 0.6.0 改动

- **24 种建筑全部换成 Blender 设计的体素蓝本。** 建筑由 JAR 内置的 `blueprints.bin` 逐块放置（由本仓库 `blender/` 目录里的 24 个设计导出，共 7031 个方块），包含屋脊与翘角、窗框花箱、灯笼旗帜、地表铺装和小径；蓝本的 y=0 层即地面层，直接落在清理好的地基上。选址、地基清理、补给箱和记录逻辑不变。
- 旧的过程式生成器（`buildStructure` 及 24 个子生成器）已移除，同一建筑种类现在只有一套固定蓝本，不再有 6 种尺寸变化；选址半径改为蓝本声明的 `radiusX/radiusZ`（3–5 格）。生物群系风格仍决定地基材质和建筑名称后缀，不再改变建筑本体方块。

## 0.5.2 改动

- **按世界判断数据包是否启用。** 不再只看全局数据包状态：每个主世界读取自己 `level.dat` 中的 `DataPacks.Enabled`，只有实际启用了 `AlpineAtlas/worldgen` 的世界才注册建筑。没有启用的世界会被跳过并在日志和 `/atlas` 中提示。
- **建筑记录随存档保存。** 记录文件从 `plugins/AlpineAtlas/buildings/<UUID>.tsv` 迁到世界文件夹内的 `alpineatlas-buildings.tsv`（Paper 26.3 的主世界路径是 `world/dimensions/minecraft/overworld/alpineatlas-buildings.tsv`），备份或迁移存档时会一起带走。旧记录在插件首次加载时自动搬移；新记录每 30 秒及停服、卸载世界时写盘，因此服务器崩溃最多丢失最近约 30 秒的新记录。
- **记录上限可配置。** `buildings.max-entries` 默认为 100000（小于 1024 时按 1024 处理），超过上限后按记录先后移除最早的条目，不再固定为 4096 条。
- **高度图语义不再依赖版本。** 选址把高度图坐标按“地表顶块”处理，从高度图值向下逐格查找；高度图直接返回首个空闲格的服务器也能找到正确的自然地表面，地表高度低于水面时仍能识别水柱。
- **水岸/冰面选址可选。** 新增 `structures.allow-waterfront`（默认 `false`，仍跳过水面和冰面）与 `structures.waterfront-max-depth`（默认 4，范围 1–16）。开启后允许建在冰面或浅水处：冰面直接作为地面，浅水柱从湖底填到地基高度，超过深度上限的水面仍跳过。
- **补给箱与记录一致。** 只有战利品箱实际放置成功，才计入“建成”数量并写入建筑记录；箱子上方被遮挡时会先尝试清理，避免出现有记录却没有箱子的建筑。
- **权限拆分。** `/atlas` 只读状态对所有人开放；`/atlas locate` 需要 `alpineatlas.locate`，`/atlas terrain` 需要 `alpineatlas.terrain`（OP 默认拥有）；`terrain` 不再先经过 `locate` 的权限检查。
- **配置升级到 config-version 3。** 读取旧配置时会自动补上新增的水岸与记录上限选项并保存。

## 0.5.1 改动

- 修正选址密度公式：先按“格子面积 / 分母”决定该格是否候选，再在格子内随机取点，任意 `chance-denominator`（1–4096）的实际密度都是精确的 1/d。
- 按 24 种建筑的实际最外沿重写声明半径（含屋檐、风车叶片、阳台、集市的朝向变化），选址中心要求“中心 ±（半径 + 1）”落在本区块内，避免写入相邻区块；屋顶外沿、地基外圈与补给箱都被坡度校验和地基清理覆盖。
- `ground()` 改用独立哨兵标记未扫描列，不再把未扫描列当作地面 y=0。
- 修正石拱门装饰块、神龛基座与篝火、石冢底层支撑等摆放瑕疵。

## 建筑配置

默认每约 12 个新区块尝试一次选址，检查地面后才会建造。海面、悬崖或不合适的地表会跳过，因而实际建筑数低于尝试数。升级时旧版默认频率 96 或 25 会自动调到 12，并保留其他自定义数值。

```yaml
structures:
  # 每多少个新区块尝试一次选址，1 到 4096；实际密度精确为 1/d
  chance-denominator: 12
  # 是否允许在冰面或浅水处选址
  allow-waterfront: false
  # 浅水柱的最大深度，1 到 16
  waterfront-max-depth: 4
buildings:
  # 每个世界保留的建筑记录上限，最小 1024
  max-entries: 100000
```

配置文件位于 `plugins/AlpineAtlas/config.yml`，修改后完整重启服务器，对之后新生成的区块生效。

## 安装与世界要求

1. 备份服务器存档和配置。维度高度变更不适合直接套用到已经生成的主世界。
2. 将 `AlpineAtlas-0.8.0.jar` 放入服务器 `plugins` 文件夹。
3. 在 `server.properties` 的 `initial-enabled-packs` 中添加 `AlpineAtlas/worldgen`，保留原有条目。

   ```properties
   initial-enabled-packs=vanilla,AlpineAtlas/worldgen
   ```

4. 启动 Paper 26.3 并创建新世界。用 `/datapack list enabled` 确认 `AlpineAtlas/worldgen` 已启用，再执行 `/atlas` 查看状态。

数据包须在世界第一次创建前启用。Paper 对新发现的插件数据包默认会自动启用并写入该世界的 `level.dat`；如需让新世界明确不启用，可在 `server.properties` 的 `initial-disabled-packs` 中加入 `AlpineAtlas/worldgen`。插件以每个世界 `level.dat` 记录的实际启用列表为准。

维度范围为 Y=-64 至 1983，海平面 Y=95。已生成区块不会自动更新地形或补刷建筑，请在新建世界或未探索区域检查效果。新高程区域都安排在远离世界出生点的位置，可用 `/atlas terrain` 传送过去。

## 地形示意

下图是生成器高度场的本地预览，不是游戏内截图。它标出高低起伏，颜色仅用于显示海平面、平原、丘陵和高山。

![AlpineAtlas 地形高度场预览](docs/terrain-overview.png)

## 建筑一览

以下 24 种建筑全部由插件内置蓝本渲染而来：

![AlpineAtlas 建筑总览](docs/buildings-overview.png)

## 原版矿物、生物群系与运行负担

- **矿物与地下。** 没有修改原版矿物生成配置或矿石生成特征。洞穴、矿脉、含水层仍使用 `minecraft:overworld` 的原版设置。表面规则只为 Y=320 以上的外露陆地补上岩石或高寒雪面（Y=700 以上为雪面），其余位置交给原版规则。因维度扩展到 Y=1983，原版矿物不会自动延伸到新增的高空层。
- **生物群系仍是原版规则。** `erosion`、`vegetation` 等直接引用 `minecraft:overworld/*`，群系由原版 `multi_noise` 决定；温度是原版温度再加高度降温（Y=170 到 1280 时温度从 0 降到 -1.28）。高海拔会系统性偏冷，雪原、冻原和裸石出现得更多。
- **世界高度。** 高度 2,048 格（128 个 section），海平面 95、云高 650；区块生成、光照、存储、内存和预生成时间都会随之上升。开放服务器前建议先用常规预生成器小范围检查负载。
- **地形求值。** `terrain_relief` 串联 14 处现实地貌（8 处直接引用，另外 6 处经 `terrain_relief_base` 引入），没有重复；每个地形密度样本约做 14 次地貌 spline 求值，生物群系 spline（`biome_continents`、`biome_ridges`、`surface_level` 等）采样时会再次求值。`earth/*.json` 共 14 个、约 6 MB（珠峰与富士山各约 1.4 万个采样点），启动时载入。
- **版本兼容。** 仅面向 Paper 26.3：`api-version: '26.3'`、`pack_format` 121、数据包使用 26.3 的密度函数类型。本项目由 26.4.1 版本降级而来并在 26.3 上验证，26.4.x 及以上未验证，升级服务器前请先测试。
- **数据包范围。** 只覆盖主世界（overworld）维度，下界与末地不受影响；只影响启用数据包的世界中新生成的区块，已有原版区块与新区块的边界会出现硬拼接。数据包 ID 为 `AlpineAtlas/worldgen`，依赖插件名保持 `AlpineAtlas`，改名会使 README 中的配置与已有世界的启用记录失效。

## 运维与迁移

- **建筑记录**保存在世界文件夹内（Paper 26.3 主世界为 `world/dimensions/minecraft/overworld/alpineatlas-buildings.tsv`），随存档备份和迁移。旧版 `plugins/AlpineAtlas/buildings/<UUID>.tsv` 在对应世界首次加载时迁移到新位置；迁移失败则继续使用旧位置并在日志中告警。
- `/atlas locate` 只在当前世界的记录中查找（最多 `buildings.max-entries` 条，超出后最早的记录被移除），记录的“最近”指已保留条目中距离最近的建筑，不包含因超限被淘汰的历史记录。
- 配置文件在升级时自动迁移到 config-version 3；服务器运行期间手动修改 `config.yml` 可能在下一次保存配置时被覆盖，请停服修改。
- 已知限制：地基清理只到 `floor + 24`，高于 24 格的树冠可能残留悬浮树叶；植被清理按“非固体且名称不含铁轨”兜底，会清掉火把、告示、藤蔓等非固体方块（仅发生在新生成区块）；默认仍跳过水面和冰面，需要水岸建筑时开启 `allow-waterfront`。

## 验证

在 Paper 26.3（build 277）服务端上对新构建做过冒烟测试：

- 启用 `AlpineAtlas/worldgen` 的新世界：插件注册成功，`/datapack list enabled` 显示数据包已启用，`/atlas`、`/atlas terrain`、`/atlas locate` 输出正常；生成 144 个新区块后，探测到 17 个补给箱，其中 11 个带插件标记且装有战利品、0 个被遮挡；建筑记录写入世界文件夹内的 `alpineatlas-buildings.tsv`。
- 通过 `initial-disabled-packs` 明确不启用数据包的新世界：插件识别到该世界未启用数据包，跳过建筑注册，`/atlas` 显示实际高度 Y=-64 至 319、海平面 63，且不注册结构生成器。
- 坡地贴合放置（0.8.0），两个不同种子的全新世界。种子 20261224：放置 27 座建筑，28 个补给箱带标记且装有战利品、0 个被遮挡；种子 777333111：放置 17 座建筑，17 个补给箱带标记且装有战利品、0 个被遮挡。
- 逐块比对放置结果与蓝本：种子 20261224 匹配 38,198 个方块、仅 1 处不符；种子 777333111 匹配 28,131 个方块、仅 2 处不符。不符项均为单个方块：蓝本期望 `minecraft:stone`，世界里却是天然的 `minecraft:granite` 或 `minecraft:dirt`，占比不足 0.01%。

## 构建

源码面向 JDK 25 和 Paper API `26.3.build.277-stable`，使用 Gradle 9.9.1 或更新版本构建。

```shell
gradle build
```

构建输出为 `build/libs/AlpineAtlas-0.8.0.jar`。

真实地貌高程样本使用的上游数据、致谢和重建步骤见 [地形数据说明](TERRAIN_DATA.md)。
