# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
