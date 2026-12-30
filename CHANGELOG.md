# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [2.0.0-rc.1] - 2026-12-30

### Added
- 新增 `scripts/build_site.py`：生成 Cloudflare Workers Static Assets 静态发布目录 `dist/`（含扁平化 `dist/pack/`、`_headers`、`index.html` 暗紫风格引导页、`bigpack-bootstrap.mrpack`、`bigpack-prism.zip`、`unsup.jar` 副本及 `/maven/diy/y2k/unsup/1.3.0/` 自托管镜像）。
- 新增 `wrangler.jsonc`（assets-only 静态配置）、`.github/workflows/deploy-pack.yml`（`cloudflare/wrangler-action@v4` 自动部署）与 `docs/auto-update.md`（修正 `bigpack_unsup.md` 过时项并记录上线配置步骤）。

### Changed
- 模组清单对齐 `[大包-1230]xm1221's BigPack 1.20.1-Fabric 0.20.1.mrpack` 并移除 `HexWright`（共 123 个 Modrinth 锁定版本 + 13 个本地静态托管 jar，全部 `< 25 MiB`；规范化英文文件名并补齐 `client`/`server`/`both` 端侧标记）。
- 升级 `unsup` 基线至 `1.3.0`（组件 UID `diy.y2k.unsup`），`unsup.ini` 启用 `preset=minecraft` 与 `behavior=semi`，域名固定为 `pack.xm1221.cn`。
- `scripts/pack_lib.py` / `scripts/validate.py` / `scripts/build.py` 支持 `source = "local"`、25 MiB / 20,000 文件硬门禁、服务端打包本地 jar 与 `kubejs` 服务端/通用目录；允许 `kubejs/assets/` 汉化资源同时拦截 `PCL/`、`options.txt`、`almightly_staff/ide/`、个人 UUID/指纹和 `.bak` 残留。

### Fixed
- 移除 `HexWright`（`hex-wright.pw.toml`、6 份 `hexwright-*.json` 及 `kubejs/assets/` 下的 `hexwright` / `hex_wright` 汉化），解决专用服务端启动时因 `ServerSeal` 校验退出导致开服失败的问题。
- 移除 `overrides/mods/` 中重复的旧快照 `overevaluate-1.0.0-b220e5e.jar`（保留 `overevaluate-1.0.0.jar`）。
- 将原 `overrides/mods/greatspellfix.toml`（Modrinth 项目 `3MxJu8SR` API 已 404）替换为已校验 SHA-256 的本地 `greatspellfix-0.1.0.jar`。
- 清洗 38 个个人状态、备份及已移除模组（Create / TConstruct / Railways 等）的残留配置文件。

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
