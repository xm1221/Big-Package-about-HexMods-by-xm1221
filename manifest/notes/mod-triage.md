# Hex BigPack v2.0 模组评审与剪枝记录

本清单记录 v1.6.4 骨架 → v2.0（Hex Casting `0.11.4` / Java 17 / L0~L4 分层）迁移过程中的全部去留决策，便于后续随时回捞或与作者沟通。

---

## 一、自研模组接入状态（xm1221 生态）

| 模组 | 层级 | 当前状态 | 说明 |
|---|---|---|---|
| `MieLib` | `L0` | `pending-publish` | 统一 `CastingVMHook` / `IotaDisplayHook` 底层库；**已上架的 4 款自研模组均硬依赖 `mielib >= 0.0.3`**，需先上架 Modrinth |
| `Abandoned Greatwork` (`abandoned-greatwork`) | `L1` | `active` (GitHub `0.0.3`) | 问天 (`hex_ponder`) + 真理水晶 + 笔记 + 法阵工程；承接主引导线（`HexGuide` 已放弃） |
| `Almightly Staff` (`almightly-staff`) | `L1` | `active` (`cNfc18lF`) | 万法之杖法术库 IDE |
| `HexAnime` (`hexanime`) | `L1` | `active` (GitHub `0.1.0+1.20.1`) | 施法动作与玩家反馈（双端，依赖 `playeranimator`） |
| `MieHex` (`miehex`) | `L2` | `active` (`pzEVNdoK`) | 替代旧版 `overrides/mods/miehex-1.0.0.jar` |
| `MieHex:Revolution` (`miehexrevolution`) | `L2` | `active` (`vmlwjgbu`) | 核心自研法术、理念方块与 Sigils 语法 |
| `HexMob` (`hexmob`) | `L2` | `pending-publish` | 结晶之地 / 晶洞生灵 / 大环 Boss（需同步更新 Hex 0.11.4 并上架 Modrinth；依赖 `terrablender`） |

---

## 二、社区 Hex 附属分类表（相对 v1.6.4 的 35+ 附属）

### 保留在 L1 / L2 / L3（已核对 Modrinth `1.20.1` Fabric）

| 模组 | 层级 | 状态 | 定位 / 备注 |
|---|---|---|---|
| `HexParse` | `L1` | `active` | 文本写咒与剪贴板互转 |
| `HexDebug` | `L1` | `active` | 断点调试器 |
| `Hexcessible` | `L1` | `active` (`client`) | 施法交互与手册增强 |
| `MoreIotas` | `L2` | `active` | 矩阵/字符串等核心 Iota 扩展 |
| `IoticBlocks` | `L2` | `active` | 方块存储 Iota 扩展（与 AGW 塑界卫道石联动） |
| `HexFlow` | `L2` | `active` | 控制流/施法流扩展（指定常驻 L2） |
| `HexPigmentPlus` | `L2` | `active` | 颜料美化小附属（小功能/美观直接进 L2） |
| `Hex Spellwheel` | `L2` | `active` (`client`) | 快捷法术轮盘小功能（小功能/美观直接进 L2） |
| `HexPose` | `L2` | `active` | 轻量信息纯化（待复核） |
| `HexThings` | `L2` | `active` | 实用小物件（待复核） |
| `Hextended` | `L2` | `active` | 法杖造型与储魔道具（待复核） |
| `HexOverpowered` | `L3` | `active` | 超模/高强度扩展，隔离至 L3 |
| `Lapisworks` | `L3` | `active` | 高强度强化与仪式扩展，隔离至 L3 |

### 挂起等待与原作者沟通（`pending-author`）

| 模组 | 层级 | 旧包状态 | 沟通目标 |
|---|---|---|---|
| `Hexal` | `L2` | 旧 `overrides/mods/hexal-fabric-1.20.1-0.3.1.jar` 哈希异常（疑私改） | 确认 0.11.4 官方兼容版与正确发布源 |
| `Hexical` | `L2` | 旧 `overrides/mods/hexical-2.0.0.jar` 未上 Modrinth | 确认 0.11.4 官方发布源/许可 |
| `HexCassettes` | `L2` | 旧 `overrides/mods/hexcassettes-2.0.0.jar` 未上 Modrinth | 确认 0.11.4 官方发布源/许可 |
| `Oneironaut` | `L2` | 旧 `overrides/mods/oneironaut-fabric-1.20.1-0.5.0.jar`；Modrinth 无 1.20.1 Fabric 版 | 确认官方源及 0.11.4 兼容版 |

### 瘦身移除候选（可按需回捞）

以下附属在 v2.0 瘦身阶段默认移出以控制模组总量（~50）与重叠面：
- `Caduceus`、`ComplexHex`、`Ephemera`、`FocalWorks`、`Hex Machina`、`HexAutomata`、`HexBoard`、`HexCellular`、`HexChanting`、`HexEcuteIf`、`HexPats`、`HexPortation`、`HexSBM`、`HexStruction`、`HexThingy`、`Hextra`、`HexWeb`、`Hexxy Dimensions`、`HexxyPlanes`、`Hierophantics`、`Phlexiful`、`Pregxxy`、`Slate Work`、`SpASM`、`YAHA`。
- 配套冷门库依赖一并移出（`krysztal-language-scala`、`jsonpatcher`、`paint`、`magiclib`、`malilib` 等，除非保留某附属需要）。

---

## 三、旧 `overrides/mods/` 14 个黑盒 Jar 处理结果

| 旧文件 | 处理方式 | 原因 |
|---|---|---|
| `ftb-chunks` / `ftb-library` / `ftb-teams` | **移除** | 非咒法瘦身原则：不带 FTB 圈地全家桶 |
| `cupboard` / `dragonfight` | **移除** | 非咒法战斗增强移除 |
| `worldreloader-2.0.0.201改2.jar` | **移除** | 私改黑盒 + 强制 Java 21 + 专用服务端崩溃 |
| `hexextra-1.0.0.jar` / `overevaluate-1.0.0.jar` / `scryglass-1.0.0.jar` | **移除** | 来源不明私发包，清零黑盒 jar |
| `miehex-1.0.0.jar` | **替换** | 改由 `manifest/layers.toml` 同步最新 Modrinth 版 `miehex` |
| `hexal` / `hexical` / `hexcassettes` / `oneironaut` | **转为 `pending-author`** | 移出 `overrides/mods/`，待沟通后改走官方发布源 |
