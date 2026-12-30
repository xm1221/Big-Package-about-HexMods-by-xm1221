# 小咩的咒法学大包

以 **Hex Casting（咒法学）** 为核心的 Minecraft **1.20.1（Fabric）** 整合包，涵盖施法编程、调试工具与多种咒法附属，支持启动游戏时自动增量更新。

- **游戏版本**：Minecraft `1.20.1` · Fabric Loader `0.20.1` · Java **17**
- **推荐内存**：6 GB 及以上
- **当前版本**：`2.0.0-rc.1`（共 136 个模组）
- **下载入口**：[https://pack.xm1221.cn](https://pack.xm1221.cn)

---

## 开始游玩

打开 [下载引导页](https://pack.xm1221.cn)，按你使用的启动器选择对应引导包。引导包体积很小，首次启动游戏时会自动下载全部模组与默认配置。

### PCL2 / HMCL / Modrinth App

1. 下载**通用引导包**（`bigpack-bootstrap.mrpack`），拖入启动器安装。
2. 确认该版本已开启**版本隔离**。
3. 打开该版本的「版本设置 → JVM 参数」，在原有参数后加一个空格，粘贴：
   ```text
   -javaagent:unsup.jar
   ```
4. 正常启动游戏，等待自动下载完成即可进入。

### Prism Launcher

1. 下载 **Prism 专用包**（`bigpack-prism.zip`），拖入 Prism 导入。
2. 直接启动游戏即可自动完成同步，无需手动填写 JVM 参数。

---

## 如何更新

整合包发布新版本后，直接重启游戏就会自动增删模组并同步默认配置。

你的个人游戏设置（`options.txt` 中的按键、画质、音量等）不会被覆盖。

---

## 常见问题

### 提示找不到 `unsup.jar`
通常是因为 PCL2 / HMCL 未开启**版本隔离**，导致游戏目录停留在 `.minecraft/`，而引导文件被放到了 `.minecraft/versions/<版本名>/`。开启版本隔离后重试，或确认 `unsup.jar` 与 `unsup.ini` 位于当前实例的游戏目录。

### 启动报错或卡住
请确认启动器使用的是 **Java 17**，并先检查当前网络是否正常。仍无法解决时，前往 [Issues](https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221/issues) 提交问题，并附上 `logs/latest.log` 或崩溃报告。

---

## 服务端开服

1. 使用 Minecraft `1.20.1` + Fabric Loader `0.20.1` + Java 17 创建服务端目录。
2. 从[下载引导页](https://pack.xm1221.cn)下载 `unsup.jar` 和 `unsup.ini` 放到服务端根目录。
3. 启动命令加上 `-javaagent:unsup.jar`（纯客户端模组会自动跳过）：
   ```bash
   java -Xmx6G -javaagent:unsup.jar -jar fabric-server-launch.jar nogui
   ```
4. 以后更新只需重启服务端。

---

## 相关链接

- [模组清单](./MODLIST.md) · [更新日志](./CHANGELOG.md) · [维护与自动部署说明](./docs/auto-update.md)
- 历史版本：[`v1.6.4-legacy`](../../tree/v1.6.4-legacy) · [`forge` 分支](../../tree/forge)
