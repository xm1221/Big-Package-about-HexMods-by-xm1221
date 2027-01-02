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

## 默认键位下发（不覆盖老玩家配置）

大包通过客户端模组 `Default Options`（`WEg59z5b` + `Balm`）配合 `unsup` 下发默认键位，**严禁直接将根目录 `options.txt` 放入 `pack/overrides/`**（`unsup 1.3.0` 不支持 Packwiz `preserve = true`，直接下发会触发冲突弹窗或重置玩家画质/语言设置）。

- 模板路径：`pack/overrides/config/defaultoptions/keybindings.txt`（服务端打包自动排除）。
- 更新方法：在干净客户端调好键位后，于游戏内执行 `/defaultoptions saveKeys`，将生成的 `config/defaultoptions/keybindings.txt` 覆盖回 `pack/overrides/config/defaultoptions/keybindings.txt`，再执行索引刷新与校验：
  ```bash
  python scripts/sync_mods.py --only default-options
  python scripts/validate.py
  python scripts/build_site.py
  ```
- 对老玩家影响：`Default Options` 仅对未在玩家 `options.txt` 中自定义过的键位生效，同时自动将控制界面的「重置按键」默认值更新为大包推荐键位，且不会修改视频/音频/语言选项。
