# 小咩的咒法学大包

以 Hex Casting（咒法学）为核心的 Minecraft 1.20.1 Fabric 整合包，启动游戏时自动更新。

需要 Java 17。

## 安装

从 [pack.xm1221.cn](https://pack.xm1221.cn) 下载：

- **.mrpack**：导入启动器并开启版本隔离，在 JVM 参数中添加 `-javaagent:unsup.jar`。
- **.zip**：导入 Prism Launcher，无需额外设置。

首次启动会下载全部模组，之后每次启动自动更新。个人设置（`options.txt`）不会被覆盖。

## 常见问题

**找不到 unsup.jar**：开启版本隔离后重试。

**其他问题**：到 [Issues](https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221/issues) 反馈，附上 `logs/latest.log`。

## 开服

将 [unsup.jar](https://pack.xm1221.cn/downloads/unsup.jar) 和 [unsup.ini](https://pack.xm1221.cn/downloads/unsup.ini) 放到 Fabric 1.20.1 服务端根目录，启动命令加上 `-javaagent:unsup.jar`：

```bash
java -javaagent:unsup.jar -jar fabric-server-launch.jar nogui
```

## 链接

[模组列表](./MODLIST.md) · [更新日志](./CHANGELOG.md)
