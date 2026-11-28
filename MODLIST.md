# 小咩的咒法学大包 — 分层模组清单 (2.0.0-alpha.1)

- Minecraft: `1.20.1` · Fabric Loader: `0.20.1` · Hex Casting: `0.11.4` · Java: `17`

## L0 底座层（运行时 / Hex Casting / 性能与 QoL / 轻量仓储） (33)

| ID | 名称 | 端侧 | 版本 | 说明 |
|---|---|---|---|---|
| `appleskin` | AppleSkin | `both` | `2.5.2+mc1.20.1` | 饱食度信息显示 |
| `architectury` | Architectury API | `both` | `9.2.14+fabric` | Architectury API |
| `backpackdisplay` | Backpack Display | `client` | `2.0.1` | 背包物品悬浮预览 |
| `cardinal-components-api` | Cardinal Components API | `both` | `5.2.3` | Hex Casting & 附属核心组件前置 |
| `cloth-config` | Cloth Config API | `both` | `11.1.136+fabric` | Cloth Config API |
| `customskinloader` | CustomSkinLoader | `client` | `15.1-Universal` | 自定义皮肤加载 |
| `entityculling` | Entity Culling | `client` | `1.12.2` | 实体渲染剔除优化 |
| `fabric-api` | Fabric API | `both` | `0.92.12+1.20.1` | Fabric API |
| `fabric-language-kotlin` | Fabric Language Kotlin | `both` | `1.14.2+kotlin.2.4.21` | Fabric Language Kotlin |
| `ferritecore` | FerriteCore | `both` | `6.0.1` | 内存占用优化 |
| `forgeconfigapiport` | Forge Config API Port | `both` | `v8.0.3-1.20.1-Fabric` | 部分多端/移植模组配置前置 |
| `hexcasting` | Hex Casting | `both` | `0.11.4` | 咒法学本体 (0.11.4) |
| `inline` | Inline | `both` | `1.20.1-1.2.2-fabric` | Hex Casting 行内图案渲染前置 |
| `iris` | Iris Shaders | `client` | `1.7.6+1.20.1` | 光影支持 |
| `jade` | Jade 🔍 | `both` | `11.13.3+fabric` | 方块/实体信息显示 |
| `jecharacters` | JustEnoughCharacters | `client` | `4.6.12` | JEI 拼音搜索 |
| `jei` | Just Enough Items (JEI) | `both` | `15.75.0.243` | 配方查询 |
| `mezzconfig` | MezzConfig | `both` | `0.7.1` | JEI 15.75+ 必需前置 |
| `modernkeybinding` | Modern KeyBinding | `client` | `1.20.X-1.2.0` | 按键冲突与组合键优化 |
| `modmenu` | Mod Menu | `client` | `7.2.2` | 模组配置菜单 |
| `patchouli` | Patchouli | `both` | `1.20.1-85-fabric` | Hexxy 之书手册前置 |
| `paucal` | PAUCAL | `both` | `0.6.0` | Hex Casting 前置 |
| `reeses-sodium-options` | Reese's Sodium Options | `client` | `mc1.20.1-1.7.2` | Sodium 设置界面优化 |
| `sodium` | Sodium | `client` | `mc1.20.1-0.5.13-fabric` | 客户端渲染优化 |
| `sodium-extra` | Sodium Extra | `client` | `mc1.20.1-0.5.9` | Sodium 扩展选项 |
| `sodiumdynamiclights` | Sodium Dynamic Lights | `client` | `fabric-1.20.1-1.0.10` | 动态光源 |
| `sodiumoptionsapi` | Sodium Options API | `client` | `fabric-1.20.1-1.0.10` | SodiumOptionsAPI 前置 |
| `sophisticatedbackpacks` | Sophisticated Backpacks (Unoffical Fabric port) | `both` | `1.20.1-3.23.4.5.110` | 精妙背包（轻量便携仓储） |
| `sophisticatedcore` | Sophisticated Core (Unofficial Fabric port) | `both` | `1.20.1-1.2.7.15.166` | 精妙核心前置 |
| `storagedrawers` | Storage Drawers | `both` | `1.20.1-12.15.1` | 储物抽屉（轻量基础存储） |
| `trinkets` | Trinkets | `both` | `3.7.2` | 饰品栏支持 |
| `xaerominimap` | Xaero's Minimap | `client` | `fabric-1.20.1-26.6.0` | 小地图 |
| `xaeroworldmap` | Xaero's World Map | `client` | `fabric-1.20.1-1.47.0` | 大地图 |

## L1 写咒工作流、引导与表现力层 (5)

| ID | 名称 | 端侧 | 版本 | 说明 |
|---|---|---|---|---|
| `abandoned-greatwork` | Abandoned Greatwork | `both` | `0.0.1-SNAPSHOT` | Abandoned Greatwork：问天教程、真理水晶、玩家笔记与法阵工程核心 |
| `almightly-staff` | Almightly Staff | `both` | `0.0.6.1` | 万法之杖：内置法术库 IDE 与 Parse 双向工作流 |
| `hexcessible` | Hexcessible | `client` | `0.3.1` | Hexcessible 施法交互与手册增强 |
| `hexdebug` | HexDebug | `both` | `0.9.1+1.20.1` | HexDebug 咒法断点调试 |
| `hexparse` | HexParse | `both` | `1.20.1-1.12.1.1` | HexParse 文本写咒与剪贴板互转 |

## L2 正式内容与轻量便利/美观扩展层 (10)

| ID | 名称 | 端侧 | 版本 | 说明 |
|---|---|---|---|---|
| `hex-spellwheel` | Hex Spell Wheel | `client` | `1.2.3+1.20.1-fabric` | Hex Spellwheel 快捷法术轮盘小功能（直接进 L2，客户端环境） |
| `hexflow` | HexFlow | `both` | `1.20.1-0.7.0` | HexFlow 控制流/施法流增强（指定常驻 L2） |
| `hexpigmentplus` | Hex Pigment Plus | `both` | `1.7.2` | HexPigmentPlus 颜料美化小附属（直接进 L2） |
| `hexpose` | Hexpose | `both` | `3.0.0` | 轻量信息纯化扩展（待复核去留） |
| `hextended` | Hextended Staves | `both` | `2.0.1` | 拓展法杖造型与储魔道具（待复核去留） |
| `hexthings` | HexThings | `both` | `0.2.0+1.20.1` | 实用咒法小物件扩展（待复核去留） |
| `ioticblocks` | IoticBlocks | `both` | `1.0.2+1.20.1` | IoticBlocks 方块 iota 交互扩展 |
| `miehex` | MieHex | `both` | `1.0.2.3+0.11.4+1.20.1-SNAPSHOT` | MieHex 自研主力附属 |
| `miehexrevolution` | MieHex:Revolution | `both` | `1.0.3.61+0.11.4` | MieHex:Revolution 自研主力附属 |
| `moreiotas` | MoreIotas | `both` | `0.1.2` | MoreIotas 核心 iota 类型扩展 |

## L3 高强度 / 超模平衡敏感层 (2)

| ID | 名称 | 端侧 | 版本 | 说明 |
|---|---|---|---|---|
| `hexoverpowered` | HexOverpowered | `both` | `1.20.1-0.12.3` | 高强度/超模咒法扩展，隔离于 L3 |
| `lapisworks` | Lapisworks | `both` | `1.5.8.6` | 高强度强化与仪式扩展，隔离于 L3 |

## L4 胶水与全局调优层 (1)

| ID | 名称 | 端侧 | 版本 | 说明 |
|---|---|---|---|---|
| `globalpacks` | Global Packs | `both` | `19.3.7` | 自动注入 overrides/global_packs/required_data 与 required_resources |

## 待发布 / 待作者确认清单 (9)

| ID | 层级 | 状态 | 端侧 | 备注 |
|---|---|---|---|---|
| `hexal` | `L2` | `pending-author` | `both` | 待与作者沟通确认 0.11.4 官方兼容版，不再保留旧私改 jar |
| `hexanime` | `L1` | `pending-publish` | `client` | 待上架 Modrinth；施法动画与状态反馈 |
| `hexcassettes` | `L2` | `pending-author` | `both` | 旧包为私发 2.0.0，待与作者沟通 0.11.4 官方发布源 |
| `hexical` | `L2` | `pending-author` | `both` | 旧包为私发 2.0.0，待与作者沟通 0.11.4 官方发布源 |
| `hexmob` | `L2` | `pending-publish` | `both` | 待上架 Modrinth（同时更新 HexMob 依赖至 Hex Casting 0.11.4） |
| `mielib` | `L0` | `pending-publish` | `both` | 待上架 Modrinth (>=0.0.3)；四款已上架自研模组均硬依赖 mielib |
| `oneironaut` | `L2` | `pending-author` | `both` | Modrinth 暂无 1.20.1 Fabric 版，待与作者沟通 |
| `playeranimator` | `L1` | `pending-publish` | `client` | HexAnime 前置，待 HexAnime 上架后一并改为 active |
| `terrablender` | `L2` | `pending-publish` | `both` | HexMob 群系生成前置，待 HexMob 上架后一并改为 active |
