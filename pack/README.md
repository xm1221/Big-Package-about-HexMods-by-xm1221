# 小咩的咒法学大包（packwiz 骨架）

基于 release **v1.6.4 / All_in_one**（MC 1.20.1 · Fabric Loader 0.18.0）用 [packwiz](https://github.com/packwiz/packwiz) 重建的可复现整合包骨架。

> 本分支只做骨架与去 KubeJS/FTB Quests，**不升级、不主动增删**其它模组。模组列表后续由小咩大改。

## 目录结构

- `pack.toml` / `index.toml`：packwiz 元数据
- `mods/*.pw.toml`：Modrinth 模组（按 v1.6.4 的 version id / 哈希钉死）
- `overrides/`：配置与未上 Modrinth（或哈希对不上）的 jar
- `REMOVED.md`：相对 v1.6.4 删除清单与原因
- `OVERRIDES.md`：overrides jar 的来源 / 许可证备注

## 常用命令

```bash
# 安装 packwiz（任选）
go install github.com/packwiz/packwiz@latest

cd pack
packwiz list
packwiz refresh
packwiz modrinth export -o ../hexmods.mrpack
# 开发服：packwiz serve
```

钉死某个 Modrinth 版本（不要用会解析成 latest 的裸 slug）：

```bash
packwiz modrinth add -y --project-id <id> --version-id <id>
```

## 导出物

CI/本地导出的 `.mrpack` 见 `/workspace/out/bigpack-packwiz/`（本机构建产物，不入库）。

## 与旧版差异（摘要）

- 移除 KubeJS 全家桶与 `kubejs/` 脚本目录
- 移除 FTB Quests 及其依赖（item-filters、questsadditions、xmod-compat、freeze-fix）与任务配置
- **保留** FTB Chunks + Teams + Library（区块宣称）
- 保留 Architectury（大量附属依赖）
- 原任务 8 章与 `guide.json`/`great_guide.json` 已另存，拟迁入 [HexGuide](https://github.com/xm1221/HexGuide)


## 导出注意

当前 packwiz 把 index 中路径以 `overrides/` 开头的文件再套一层，导出后请运行：

```bash
python3 scripts/fix-mrpack-overrides.py raw.mrpack fixed.mrpack
```

## 无头服务端冒烟备注

- 需 **Java 21+**（`worldreloader` 声明 depends java>=21；若不用该模组可用 17）
- 专用服务端请去掉/勿装：`mcwifipnp`（会在服务端入口调用客户端类崩溃）、以及明显客户端模组
- `worldreloader` 在专用服务端会因 AutoConfig GUI API 崩溃，冒烟时可临时移出 `mods/`
