# 小咩的咒法学大包

xm1221 制作的 Minecraft 咒法学（Hex Casting）整合包。

- **Fabric 线（维护中）**：见 [`pack/`](./pack/) — packwiz 可复现骨架（基于 v1.6.4，已移除 KubeJS / FTB Quests）
- **Forge 线**：已停更（历史见 `forge` 分支）

## packwiz 快速上手

```bash
cd pack
packwiz list
packwiz refresh
packwiz modrinth export -o ../hexmods.mrpack
python3 scripts/fix-mrpack-overrides.py ../hexmods.mrpack ../hexmods-fixed.mrpack
```

详情与删除清单见 `pack/README.md`、`pack/REMOVED.md`、`pack/OVERRIDES.md`。
