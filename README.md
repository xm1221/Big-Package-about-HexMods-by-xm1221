# 小咩的咒法学大包

以 Hex Casting（咒法学）为核心的 Minecraft 1.20.1 Fabric 整合包，启动游戏时自动更新。

需要 Java 17。

## 安装

从 [pack.xm1221.cn](https://pack.xm1221.cn) 下载：

- **.mrpack**：导入启动器并开启版本隔离，在 JVM 参数中添加 `-javaagent:unsup.jar`。
- **.zip**：导入 Prism Launcher，无需额外设置。

国内直连拉不动时，改用页面上的**国内镜像源**（`bigpack-cn.mrpack` / `bigpack-cn.zip`，使用 MCIM `mod.mcimirror.top`）；网络通畅时优先用默认源（计入模组作者的 Modrinth 下载量）。

首次启动会下载全部模组，之后每次启动自动更新。个人设置（`options.txt`）不会被覆盖。

## 常见问题

**找不到 unsup.jar**：开启版本隔离后重试。

**自动更新仍失败**：前往 [GitHub Releases](https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221/releases/latest) 下载完整包。不带 `auto-update` 的版本无需添加 `-javaagent:unsup.jar`；带 `auto-update` 的版本仍含全部模组，额外内置 unsup，加上上方参数即可自动更新。

**其他问题**：到 [Issues](https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221/issues) 反馈，附上 `logs/latest.log`。

## 开服

将 [unsup.jar](https://pack.xm1221.cn/downloads/unsup.jar) 和 [unsup.ini](https://pack.xm1221.cn/downloads/unsup.ini)（国内服改用 [unsup-cn.ini](https://pack.xm1221.cn/downloads/unsup-cn.ini) 并重命名为 `unsup.ini`）放到 Fabric 1.20.1 服务端根目录，启动命令加上 `-javaagent:unsup.jar`：

```bash
java -javaagent:unsup.jar -jar fabric-server-launch.jar nogui
```

也可以直接从 [GitHub Releases](https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221/releases/latest) 下载完整版 `*-server.zip`（不自动更新）或 `*-server-auto-update.zip`（内置 unsup）。

## 链接

[模组列表](./MODLIST.md) · [更新日志](./CHANGELOG.md)
