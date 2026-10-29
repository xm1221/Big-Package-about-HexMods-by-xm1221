# Overrides 模组清单（未走 packwiz Modrinth 引用）

这些 jar 的 sha1 无法在 Modrinth `version_file` 命中，或版本未上架，故放入 `overrides/mods/` 以保证可复现。

| 文件 | 许可证 | 来源 | 说明 |
|---|---|---|---|
| `cupboard-fabric-1.20.1-2.7.jar` | All Rights Reserved? | https://www.curseforge.com/minecraft/mc-mods/cupboard | 作者 someaddon；CurseForge 常见，Modrinth 无同名；dragonfight 依赖 sha1=`33f853230169…` |
| `dragonfight-fabric-1.20.1-4.7.jar` | All Rights Reserved? | https://www.curseforge.com/minecraft/mc-mods/dragonfight | someaddon；依赖 cupboard sha1=`159ccbac90dc…` |
| `ftb-chunks-fabric-2001.3.6.jar` | All Rights Reserved (FTB) | https://www.curseforge.com/minecraft/mc-mods/ftb-chunks-fabric | CurseForge only；保留（非任务线） sha1=`5bb9152187a1…` |
| `ftb-library-fabric-2001.2.12.jar` | All Rights Reserved (FTB) | https://www.curseforge.com/minecraft/mc-mods/ftb-library-fabric | Chunks/Teams 依赖 sha1=`974823aa0fcb…` |
| `ftb-teams-fabric-2001.3.2.jar` | All Rights Reserved (FTB) | https://www.curseforge.com/minecraft/mc-mods/ftb-teams-fabric | Chunks 依赖 sha1=`fcfc1afb1aef…` |
| `hexal-fabric-1.20.1-0.3.1.jar` | MIT | https://github.com/Talia-12/Hexal | 文件名与 Modrinth 0.3.1 一致但 sha1 不同（可能本地改包）；未用 packwiz 引用以免哈希不匹配 sha1=`938a6233a624…` |
| `hexcassettes-2.0.0.jar` | MIT | https://github.com/miyucomics/hexcassettes | Modrinth 最高 1.1.x，本 jar 为 2.0.0（未上架/私发） sha1=`b5ae5a941de1…` |
| `hexextra-1.0.0.jar` | MIT? | 未知/本地 | Modrinth 无此项目；疑似自研/私发包，需确认许可证 sha1=`a0ba0a002b3d…` |
| `hexical-2.0.0.jar` | MIT | https://github.com/miyucomics/hexical | Modrinth 最高约 1.5.x，本 jar 为 2.0.0（未上架/私发） sha1=`99f811dbbe7f…` |
| `miehex-1.0.0.jar` | MIT | https://github.com/xm1221/miehex-1.21.1-fabric-neoforge | 1.0.0 旧构建；Modrinth 现有版本号不同 sha1=`b7adf58f957f…` |
| `oneironaut-fabric-1.20.1-0.5.0.jar` | MIT | https://github.com/beholderface/oneironaut | Modrinth 最高约 0.4.x，本 jar 0.5.0（未上架/更新） sha1=`4629c7a1acfd…` |
| `overevaluate-1.0.0.jar` | MIT? | 未知/本地 | Modrinth 无此项目；疑似自研/私发包 sha1=`98d490bf57c7…` |
| `scryglass-1.0.0.jar` | MIT? | 未知/本地 | Modrinth 无此项目；疑似自研/私发包 sha1=`5ed6001bd93e…` |
| `worldreloader-2.0.0.201改2.jar` | 未知 | 本地改包（文件名含「改2」) | 明确为改包，不可用上游哈希复现；保留 overrides sha1=`a3fa993ab192…` |
