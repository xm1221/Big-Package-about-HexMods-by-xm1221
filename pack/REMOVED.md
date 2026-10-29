# 已移除项（相对 v1.6.4 All_in_one）

## 索引中的 Modrinth 模组（不再写入 packwiz）

| 模组 | 原因 |
|---|---|
| kubejs-fabric-2001.6.5-build.16 | 移除 KubeJS 体系 |
| kubejsadditions-fabric-4.3.4 | KubeJS 附属 |
| rhino-fabric-2001.2.3-build.10 | KubeJS 脚本引擎依赖 |
| AdvJS-2001fabric-2.9.4 | KubeJS/Advancement 脚本 |
| entityjs-0.3.5-1.20.1-fabric | 依赖 KubeJS 的实体脚本 |
| ftbquestsfreezefix-fabric-1.0.0-1.20.1 | 仅服务 FTB Quests |

## Overrides 中移除的 jar

| 模组 | 原因 |
|---|---|
| ftb-quests-fabric-2001.4.18 | FTB Quests 本体 |
| questsadditions-fabric-1.20.1-1.4.6 | Quests 拓展 |
| item-filters-fabric-2001.1.0-build.59 | Quests 依赖 |
| ftb-xmod-compat-fabric-2.1.3 | Quests/FTB 兼容桥 |
| probejs-6.0.1-fabric | KubeJS 类型提示工具 |

## 配置 / 脚本目录

- `overrides/kubejs/`（含 `guide.json` / `great_guide.json`、startup/server/client scripts、patchouli 覆盖）整树删除
- `overrides/config/ftbquests/` 整树删除
- `overrides/defaultconfigs/ftbquests/`、`ftbxmodcompat/` 删除
- `config/ftbxmodcompat.snbt` 等任务相关配置删除

## 保留说明

- **Architectury**：大量 Hex 附属依赖，保留
- **FTB Chunks + FTB Teams + FTB Library**：区块宣称玩法独立于任务线，故保留在 overrides（CurseForge only）
- 原 `guide.json` / `great_guide.json` 与 8 章任务内容已拷贝到 `/workspace/out/bigpack-packwiz/legacy-guide/` 供 HexGuide 迁入调研，不打进整合包

