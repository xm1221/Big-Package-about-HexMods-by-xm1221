#!/usr/bin/env python3
"""packwiz modrinth export 会把 index 里 path=overrides/... 再套一层 overrides/。用法: python3 scripts/fix-mrpack-overrides.py in.mrpack out.mrpack"""
import zipfile, sys
src, dst = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        name = info.filename
        data = zin.read(info)
        if name.startswith("overrides/overrides/"):
            name = "overrides/" + name[len("overrides/overrides/"):]
        zout.writestr(name, data)
print("wrote", dst)
