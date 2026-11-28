# 小咩的咒法学大包（Hex BigPack v2）

xm1221 制作的 Minecraft **1.20.1 · Fabric · Hex Casting 0.11.4 · Java 17** 咒法学整合包。

对外统一发布单一 **All-in-One** 整合包（客户端 `.mrpack` + 自动剥离客户端模组的独立服务端包）；仓库内部采用 **L0 ~ L4 分层治理**，确保底座清晰、易排错、易扩展。

> 历史 v1.6.4 版本（含旧 `fabric/`、`ftb_old/`）已通过 git tag [`v1.6.4-legacy`](../../tree/v1.6.4-legacy) 留档，Forge 线历史见 `forge` 分支。

## 内部 L0 ~ L4 分层架构

| 层级 | 职责 | 说明 |
|---|---|---|
| **L0 底座层** | 运行时 / Hex Casting `0.11.4` / `MieLib` / 性能与 QoL / 轻量仓储 | Sodium 系、JEI+拼音、Jade、Xaero、精妙背包、储物抽屉 |
| **L1 工作流与引导** | 写咒 IDE、调试、教程引导与施法动画 | **Abandoned Greatwork**（问天教程/真理水晶/笔记）、**Almightly Staff**、HexAnime、HexParse、HexDebug、Hexcessible |
| **L2 正式内容扩展** | 自研主力 + 精选社区核心大附属 + 轻量便利/美观小附属 | `MieHex`、`MieHex:Revolution`、`HexMob`、MoreIotas、IoticBlocks、**HexFlow**、**HexPigmentPlus**、**Hex Spellwheel** 等 |
| **L3 高强度扩展** | 超模 / 平衡敏感的强力附属 | `HexOverpowered`、`Lapisworks` |
| **L4 胶水与调优** | 全局数据包/资源包自动注入与白板配置 | `Global Packs`（自动加载 `pack/overrides/global_packs/required_data` 与 `required_resources`） |

详情与待同步/待沟通模组清单见 [`manifest/layers.toml`](./manifest/layers.toml) 与 [`manifest/notes/mod-triage.md`](./manifest/notes/mod-triage.md)。

## 维护常用命令（Python 3.11+ 标准库，无需本地安装 packwiz）

```bash
# 1. 从 Modrinth 同步 active 模组到 pack/mods/*.pw.toml 并刷新 index.toml
python scripts/sync_mods.py

# 仅同步自研模组
python scripts/sync_mods.py --first-party-only

# 2. 强校验分层清单、side 端侧标记、overrides 洁净度与 index 哈希
python scripts/validate.py

# 3. 导出客户端 .mrpack、服务端包（自动剔除 client-only）与 MODLIST.md
python scripts/build.py --client --server --write-modlist

# 导出带服务端 jar 的开服整合包 / 按层导出排错子集
python scripts/build.py --server --download-server-jars
python scripts/build.py --layers L0,L1,L2 --client

# 4. Java 17 无头服务端冒烟测试
python scripts/smoke_server.py --skip-blocked
```
