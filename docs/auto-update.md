# 维护说明

## 发布

1. 修改 `manifest/layers.toml` 与 `pack/`。
2. 本地检查：
   ```bash
   python scripts/validate.py
   python scripts/build_site.py   # 输出 dist/（含 pack/ 与 MCIM 镜像 pack-cn/）
   ```
3. 推送 `v*` tag，`deploy-pack.yml` 会构建 `dist/` 并部署到 `pack.xm1221.cn`。

如需手动部署到 **Cloudflare Pages**（`dist/` 已直接兼容 Pages 与 Workers Static Assets）：

```bash
npx wrangler pages deploy dist --project-name=hex-bigpack
```

## 首次部署配置

1. GitHub 仓库 Secret：`CLOUDFLARE_API_TOKEN`（Workers Scripts: Edit + Account Settings: Read；若改用 Pages 则加 Cloudflare Pages: Edit）。
2. 首次部署后，在 Cloudflare 的 `hex-bigpack` 上绑定自定义域名 `pack.xm1221.cn`。

## dist/ 结构

| 路径 | 用途 |
|---|---|
| `pack/` | 默认 packwiz 根目录，模组从 `cdn.modrinth.com` 下载 |
| `pack-cn/` | 国内镜像 packwiz 根目录，Modrinth 模组走 MCIM（`mod.mcimirror.top`），本地 jar 复用 `pack/mods/` |
| `downloads/bigpack.mrpack`、`bigpack.zip` | 默认引导包 / Prism 实例 |
| `downloads/bigpack-cn.mrpack`、`bigpack-cn.zip` | 国内镜像引导包 / Prism 实例 |
| `downloads/unsup.jar`、`unsup.ini`、`unsup-cn.ini` | 服务端用 |
| `maven/` | Prism 组件的 unsup 镜像 |

单文件需小于 25 MiB、总文件数小于 20,000，`build_site.py` 会强制检查。
