# 维护说明

## 发布

1. 修改 `manifest/layers.toml` 与 `pack/`。
2. 本地检查：
   ```bash
   python scripts/validate.py
   python scripts/build_site.py   # 输出 dist/
   ```
3. 推送 `v*` tag，`deploy-pack.yml` 会构建 `dist/` 并部署到 `pack.xm1221.cn`。

## 首次部署配置

1. GitHub 仓库 Secret：`CLOUDFLARE_API_TOKEN`（Workers Scripts: Edit + Account Settings: Read）。
2. 首次部署后，在 Cloudflare 的 `hex-bigpack` Worker 上绑定自定义域名 `pack.xm1221.cn`。

## dist/ 结构

| 路径 | 用途 |
|---|---|
| `pack/` | packwiz 根目录，unsup 读取 `pack/pack.toml` |
| `downloads/bigpack.mrpack` | 引导包（unsup.jar + unsup.ini） |
| `downloads/bigpack.zip` | Prism 实例，内置 unsup 组件 |
| `downloads/unsup.jar`、`downloads/unsup.ini` | 服务端用 |
| `maven/` | Prism 组件的 unsup 镜像 |

单文件需小于 25 MiB，`build_site.py` 会检查。
