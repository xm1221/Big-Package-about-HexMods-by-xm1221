# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.0-bp.2.3] - 2027-01-02

### Added
- 客户端新增 `Default Options`（`18.0.6+fabric-1.20.1`）与 `Balm`（`7.3.44+fabric-1.20.1`），通过 `config/defaultoptions/keybindings.txt` 随 `unsup` 下发大包默认键位（不覆盖老玩家已有键位与画质/语言设置，服务端构建自动排除）。
- 新增 `config/mielib_pattern_overrides.json`（配合 `MieLib 0.0.5+1.20.1`）：自动扫描并消解图案笔顺冲突、确定性锁定原版 `hexcasting:get_media`（`dde`）优先，并将 `hextrapats:swap_vec_list` 重映射为 `NORTH_EAST / eqqqqqdeeeq`、`hextrapats:round/exact` 重映射为 `EAST / qwaawq`，实现冲突图案双活并自动防大法术撞车。

### Changed
- `Abandoned Greatwork` 升级至 `0.0.4`（GitHub Releases，内嵌 `MieLib 0.0.5+1.20.1`）：探古之眼与探古寻迹全面改为异步群系搜索 + 跨 tick 分帧结构搜索 + 空间缓存与冷却/并发防卡服保护，新增原地盘旋探寻态。

## [2.0.0-bp.2.2] - 2026-12-31

### Added
- `Abandoned Greatwork` `0.0.3`（GitHub Releases）。
- `HexAnime` `0.1.0+1.20.1`（GitHub Releases）。
- 下载站支持 MCIM 国内镜像源（`pack-cn/`）；GitHub Release 同时提供普通完整包与内置 unsup 的 `auto-update` 完整包。

### Fixed
- 补齐构建脚本对 `source = "github"` 模组的支持（`build_site.py`、`build.py`、`sync_mods.py`），并将 `hexanime` 端侧标记修正为双端（`both`）。

## [2.0.0-bp.2.1] - 2026-12-30

### Added
- CustomSkinLoader `15.2` 及精简皮肤源配置。

### Changed
- MieHex:Revolution 升级至 `1.0.3.8+0.11.4`。

## [2.0.0-bp.1] - 2026-12-30

### Changed
- 模组列表改为 1230 版整合包，共 136 个模组。
- 改用 unsup 自动更新，更新地址为 `pack.xm1221.cn`。

### Removed
- HexWright（专用服务端无法启动）。
- 重复的 Overevaluate 旧版本。

## [2.0.0-alpha.1] - 2026-11-28

### Changed
- 归档旧版 v1.6.4 至 `v1.6.4-legacy` tag，干净重写 `main` 分支，移除历史 `fabric/`、`ftb_old/` 与脏 `overrides/config/` 残留。
- 技术基线升级至 Minecraft `1.20.1` · Fabric Loader `0.20.1` · **Hex Casting `0.11.4`** · **Java 17**。
- 建立 **L0~L4 内部五层治理清单**（`manifest/layers.toml` + `manifest/lock.json`），对外维持单一 All-in-One 形态。
- 用 **Abandoned Greatwork** 承接核心教程与探索引导，放弃 `HexGuide`。
- 大幅瘦身非咒法模组（保留性能/QoL 与精妙背包/储物抽屉）与黑盒 `overrides/mods/` jar。

### Added
- `scripts/sync_mods.py`、`scripts/validate.py`、`scripts/build.py`、`scripts/smoke_server.py` 纯 Python 标准库构建与校验工具链。
- `Global Packs` 全局数据包/资源包自动注入骨架（`pack/overrides/global_packs/`）。
- GitHub Actions 自动校验与无头服务端冒烟工作流（`.github/workflows/verify.yml`）及发版工作流（`.github/workflows/release.yml`）。
