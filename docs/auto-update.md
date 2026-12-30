# Hex BigPack 自动更新架构与上线指南（packwiz + unsup v1.3.0 + Cloudflare Workers Static Assets）

对外分发域名：**`https://pack.xm1221.cn`**（清单入口：`https://pack.xm1221.cn/pack/pack.toml`）。

## 相对于初版 `bigpack_unsup.md` 的过时项修正

| 项目 | 初版计划写法 | 实际情况（2026-12 核查） | 本仓库采用 |
| :--- | :--- | :--- | :--- |
| `unsup` 仓库与 Prism 组件 | `unascribed/unsup`、`com.unascribed.unsup.json` | GitHub 仓库已归档为 TOMBSTONE，迁移至 Forgejo `exa/unsup`；v1.3.0 起组件 UID 与 Maven 组改为 **`diy.y2k.unsup`**（`diy.y2k.unsup.json`） | `unsup 1.3.0` + `diy.y2k.unsup.json`，并在 `pack.xm1221.cn/maven/` 自托管镜像 |
| `unsup.ini` 模板 | 仅含 `version` / `source_format` / `source` | 缺少 `preset=minecraft`（不会开启 `use_envs=true`、`recognize_nogui=true`、`update_mmc_pack=true`）；`behavior` 默认 `manual` 每次都弹窗 | 启用 `preset=minecraft` + `behavior=semi` + 咒法学暗紫 `[colors]` + `[branding]` |
| `unsup` 国内冷启动 | 担心首次拉取 GUI 原生依赖库卡死 | `unsup v1.3.0` 已加入 `exa.y2k.diy` 非 CDN 兜底重试，且不再依赖 OkHttp/Kotlin stdlib | 保留实测项；同时自托管 `unsup.jar` 与 Maven 镜像减少对海外源依赖 |
| 静态托管方案 | Cloudflare Pages（`wrangler pages deploy`） | Pages 仍可用未弃用，但 Cloudflare 官方对新静态项目推荐 **Workers Static Assets**（同样 25 MiB/文件、20,000 文件、静态请求免费无限、支持 `_headers`） | `wrangler.jsonc`（纯静态 assets-only，无 `main` 脚本）+ `cloudflare/wrangler-action@v4` |
| `packwiz` CLI | 流水线安装 `packwiz` 执行 `refresh` | `packwiz` 无正式 GitHub Release（404）；本仓库已有纯 Python 3.11+ 标准库引擎 | 使用 `scripts/validate.py` + `scripts/build_site.py`（零 Go 依赖） |
| 服务端同步工具 | 推荐 `packwiz-installer-bootstrap` | 停留在 `v0.0.3`（2020 年），运行时从 GitHub 拉取 `packwiz-installer.jar`，国内服易超时 | 推荐直接用同一份 `unsup.jar`（`preset=minecraft` 自动识别 `nogui` 并跳过 `client` 模组） |
| `pack/` 目录结构 | 把 `overrides/` 当作扁平根 | 仓库内 `pack/overrides/` 服务于 `build.py` 导出 `.mrpack`；给 `unsup` 读取时必须扁平化 | `scripts/build_site.py` 自动扁平输出到 `dist/pack/` 并重新计算 `index.toml` / `pack.toml` SHA-256 |
| 自研模组与本地依赖状态 | 含已放弃的 `HexGuide`；未提及 JiJ `mielib` | `HexGuide` 已放弃；`almightly_staff` / `miehex` / `miehex_revolution` 已通过 JiJ 内嵌 `mielib`；原 `overrides/mods/` 存在重复 `overevaluate` 和已 404 的 `greatspellfix.toml` | 严格以 `[大包-1230]` 整合包为准；去重保留 `overevaluate-1.0.0.jar`，固化已校验的 `greatspellfix-0.1.0.jar` |

## 静态产物目录（`dist/`）

```text
dist/
├── _headers                                  # pack.toml / index.toml / unsup.sig 禁用缓存
├── 404.html
├── index.html                                # 玩家引导页（暗紫主题、零外部 CDN、一键复制 JVM 参数）
├── pack/                                     # unsup 与服务端共用的扁平 packwiz 根目录
│   ├── pack.toml
│   ├── index.toml
│   ├── mods/                                 # 123 个 .pw.toml (sha512) + 13 个本地 .jar (< 25 MiB)
│   ├── config/                               # 已清洗个人 UUID / 指纹 / .bak / 废弃模组配置
│   └── kubejs/                               # 汉化资源（8 模组 zh_cn.json）
├── downloads/
│   ├── unsup.jar                             # unsup-1.3.0.jar 自托管副本
│   ├── unsup.ini                             # 默认配置副本
│   ├── bigpack-bootstrap.mrpack              # PCL2 / HMCL / Modrinth App 空壳引导包
│   └── bigpack-prism.zip                     # Prism 专用包（内置 diy.y2k.unsup.json）
└── maven/diy/y2k/unsup/1.3.0/                # Prism 自托管 Maven 镜像 + sha1/sha256/sha512
```

## 启用自动部署需完成的 Cloudflare 配置（仅一次）

1. **创建 Workers Token**：在 Cloudflare Dashboard → My Profile → API Tokens 创建仅授权 `Account -> Workers Scripts -> Edit` 的 Token（若改用 Pages 则选 `Cloudflare Pages -> Edit` 并将 `deploy-pack.yml` 改为 `wrangler pages deploy dist --project-name=hex-bigpack`）。
2. **写入 GitHub Secrets**（仓库 Settings → Secrets and variables → Actions）：
   - `CLOUDFLARE_API_TOKEN`
   - `CLOUDFLARE_ACCOUNT_ID`
3. **绑定自定义域名**：首次执行 `Deploy Pack to Cloudflare` workflow（或本地 `npx wrangler deploy`）后，在 Cloudflare Dashboard → Workers & Pages → `hex-bigpack` → Settings → Domains & Routes 添加自定义域 **`pack.xm1221.cn`**。
4. **验证缓存头**：
   ```bash
   curl -I https://pack.xm1221.cn/pack/index.toml
   # 预期包含: Cache-Control: no-cache, no-store, must-revalidate
   ```

## 本地维护命令

```bash
# 校验清单、端侧、本地 jar sha256、个人文件黑名单与 25 MiB 限制
python scripts/validate.py

# 构建 dist/ 静态站（含 25 MiB / 20,000 文件硬门禁）
python scripts/build_site.py

# 构建完整客户端 .mrpack、独立服务端 zip（自动剔除 client-only）并更新 MODLIST.md
python scripts/build.py --client --server --write-modlist

# 无头服务端启动冒烟测试（Java 17）
python scripts/smoke_server.py --timeout 240
```

## 上线前人工验收清单

- [ ] 国内无代理冷启动测试：空白实例导入空壳包后确认 `unsup 1.3.0` 与全部 Mod 拉取成功
- [ ] PCL2 / HMCL / Prism 三大启动器全链路实测（含未开版本隔离的排错提示确认）
- [ ] 增量更新测试：新增 1 Mod + 改 1 config + 删 1 旧 Mod，验证重启对齐且不覆盖 `options.txt`
- [ ] 缓存头生效验证：`curl -I https://pack.xm1221.cn/pack/index.toml`
- [ ] 服务端对齐测试：验证服务端同步后未混入 `client` 模组
