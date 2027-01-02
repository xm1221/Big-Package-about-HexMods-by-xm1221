#!/usr/bin/env python3
"""Build client .mrpack, stripped server zip, and MODLIST.md from manifest/layers.toml."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
import zipfile
from typing import Any

from pack_lib import (
    CACHE_DIR,
    OVERRIDES_DIR,
    REPO_ROOT,
    VALID_LAYERS,
    fetch_unsup_jar,
    http_download,
    load_layers,
    load_lock,
    render_unsup_ini,
    resolve_blocked_mods,
    sha512_bytes,
)


def select_mods(
    mods: dict[str, dict[str, Any]],
    layers_filter: set[str] | None,
    skip_blocked: bool,
) -> list[tuple[str, dict[str, Any]]]:
    blocked = resolve_blocked_mods(mods)
    selected: list[tuple[str, dict[str, Any]]] = []
    for mid, entry in sorted(mods.items()):
        if entry.get("status") != "active":
            continue
        if layers_filter is not None and entry["layer"] not in layers_filter:
            continue
        if skip_blocked and blocked.get(mid):
            print(f"[SKIP-BLOCKED] {mid} (blocked by {', '.join(blocked[mid])})")
            continue
        selected.append((mid, entry))
    return selected


def build_client_mrpack(
    meta: dict[str, Any],
    selected: list[tuple[str, dict[str, Any]]],
    lock_mods: dict[str, Any],
    out_path: pathlib.Path,
    include_global_packs: bool,
    *,
    unsup_jar: pathlib.Path | None = None,
    unsup_ini: str | None = None,
) -> pathlib.Path:
    allowed_local_jars = {
        entry["filename"]
        for _, entry in selected
        if entry.get("source") in ("local", "override-temp") and entry.get("filename")
    }
    files: list[dict[str, Any]] = []
    for mid, entry in selected:
        if entry.get("source") not in ("modrinth", "github"):
            continue
        lentry = lock_mods[mid]
        side = entry["side"]
        files.append({
            "path": f"mods/{lentry['filename']}",
            "hashes": {
                "sha1": lentry["sha1"],
                "sha512": lentry["sha512"],
            },
            "env": {
                "client": "required" if side in ("both", "client") else "unsupported",
                "server": "required" if side in ("both", "server") else "unsupported",
            },
            "downloads": [lentry["url"]],
            "fileSize": lentry["size"],
        })

    auto_update = unsup_jar is not None and unsup_ini is not None
    index_obj = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": f"{meta['pack_version']}-auto-update" if auto_update else meta["pack_version"],
        "name": f"{meta['pack_name']}（自动更新）" if auto_update else meta["pack_name"],
        "summary": f"Hex Casting {meta['hexcasting']} Pack ({meta['mc']} Fabric {meta['fabric_loader']})",
        "dependencies": {
            "minecraft": meta["mc"],
            "fabric-loader": meta["fabric_loader"],
        },
        "files": files,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("modrinth.index.json", json.dumps(index_obj, indent=2, ensure_ascii=False) + "\n")
        if OVERRIDES_DIR.exists():
            for p in sorted(OVERRIDES_DIR.rglob("*")):
                if not p.is_file() or p.name.endswith(".local.jar"):
                    continue
                rel = p.relative_to(OVERRIDES_DIR).as_posix()
                if rel.startswith("mods/") and p.name not in allowed_local_jars:
                    continue
                if not include_global_packs and (rel.startswith("global_packs/") or rel.startswith("kubejs/")):
                    continue
                zout.write(p, f"overrides/{rel}")
        if auto_update:
            assert unsup_jar is not None and unsup_ini is not None
            zout.write(unsup_jar, "overrides/unsup.jar")
            zout.writestr("overrides/unsup.ini", unsup_ini.encode("utf-8"))

    print(
        f"[CLIENT] Built {out_path} ({len(files)} remote + {len(allowed_local_jars)} local mods, "
        f"auto_update={auto_update})"
    )
    return out_path


def download_cached_jar(lentry: dict[str, Any]) -> pathlib.Path:
    jar_cache = CACHE_DIR / "jars"
    cached = jar_cache / f"{lentry['sha512'][:12]}-{lentry['filename']}"
    if cached.exists() and sha512_bytes(cached.read_bytes()) == lentry["sha512"]:
        return cached
    data = http_download(lentry["url"], cached)
    actual_sha512 = sha512_bytes(data)
    if actual_sha512 != lentry["sha512"]:
        cached.unlink(missing_ok=True)
        raise RuntimeError(f"SHA512 mismatch downloading {lentry['filename']}")
    return cached


def build_server_zip(
    meta: dict[str, Any],
    selected: list[tuple[str, dict[str, Any]]],
    lock_mods: dict[str, Any],
    out_path: pathlib.Path,
    download_jars: bool,
    include_global_packs: bool,
    *,
    unsup_jar: pathlib.Path | None = None,
    unsup_ini: str | None = None,
) -> pathlib.Path:
    server_mods = [(mid, entry) for mid, entry in selected if entry["side"] in ("both", "server")]
    excluded_client = [mid for mid, entry in selected if entry["side"] == "client"]
    server_local_jars = {
        entry["filename"]
        for _, entry in server_mods
        if entry.get("source") in ("local", "override-temp") and entry.get("filename")
    }

    manifest_obj = {
        "name": meta["pack_name"],
        "version": meta["pack_version"],
        "minecraft": meta["mc"],
        "fabric_loader": meta["fabric_loader"],
        "java": meta["java"],
        "server_mods": [
            {
                "id": mid,
                "layer": entry["layer"],
                "source": entry["source"],
                "filename": lock_mods[mid]["filename"],
                "url": lock_mods[mid]["url"],
                "sha512": lock_mods[mid]["sha512"],
            }
            for mid, entry in server_mods
            if entry.get("source") in ("modrinth", "github")
        ],
        "local_server_jars": sorted(server_local_jars),
        "excluded_client_only": excluded_client,
    }

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("server-manifest.json", json.dumps(manifest_obj, indent=2, ensure_ascii=False) + "\n")
        if OVERRIDES_DIR.exists():
            for p in sorted(OVERRIDES_DIR.rglob("*")):
                if not p.is_file() or p.name.endswith(".local.jar"):
                    continue
                rel = p.relative_to(OVERRIDES_DIR).as_posix()
                if rel.startswith("config/"):
                    if rel.startswith("config/defaultoptions/"):
                        continue
                    zout.write(p, rel)
                elif rel.startswith("mods/") and p.name in server_local_jars:
                    zout.write(p, rel)
                elif include_global_packs and (
                    rel.startswith("global_packs/required_data/")
                    or rel.startswith("kubejs/server_scripts/")
                    or rel.startswith("kubejs/startup_scripts/")
                    or rel.startswith("kubejs/data/")
                    or rel.startswith("kubejs/config/")
                ):
                    zout.write(p, rel)

        if download_jars:
            for mid, entry in server_mods:
                if entry.get("source") not in ("modrinth", "github"):
                    continue
                lentry = lock_mods[mid]
                jar_path = download_cached_jar(lentry)
                zout.write(jar_path, f"mods/{lentry['filename']}")

        auto_update = unsup_jar is not None and unsup_ini is not None
        if auto_update:
            assert unsup_jar is not None and unsup_ini is not None
            zout.write(unsup_jar, "unsup.jar")
            zout.writestr("unsup.ini", unsup_ini.encode("utf-8"))

    print(
        f"[SERVER] Built {out_path} "
        f"({len(server_mods)} server mods incl. {len(server_local_jars)} local jars, "
        f"{len(excluded_client)} client-only excluded, jars={download_jars}, auto_update={auto_update})"
    )
    return out_path


def write_modlist_md(
    meta: dict[str, Any],
    mods: dict[str, dict[str, Any]],
    lock_mods: dict[str, Any],
    dest: pathlib.Path,
) -> None:
    layer_titles = {
        "L0": "L0 底座层（运行时 / Hex Casting / 性能与 QoL / 功能与装饰）",
        "L1": "L1 写咒工作流、引导与修复层",
        "L2": "L2 正式内容与咒法附属扩展层",
        "L3": "L3 高强度 / 超模平衡敏感层",
        "L4": "L4 胶水与汉化资源层",
    }
    lines = [
        f"# {meta['pack_name']} — 分层模组清单 ({meta['pack_version']})",
        "",
        f"- Minecraft: `{meta['mc']}` · Fabric Loader: `{meta['fabric_loader']}` · Hex Casting: `{meta['hexcasting']}` · Java: `{meta['java']}`",
        f"- 自动更新源: `https://{meta['pack_domain']}/pack/pack.toml`",
        "",
    ]
    for layer in VALID_LAYERS:
        active_in_layer = [
            (mid, e) for mid, e in sorted(mods.items())
            if e["layer"] == layer and e["status"] == "active"
        ]
        if not active_in_layer:
            continue
        lines.append(f"## {layer_titles[layer]} ({len(active_in_layer)})")
        lines.append("")
        lines.append("| ID | 名称 | 来源 | 端侧 | 版本 | 说明 |")
        lines.append("|---|---|---|---|---|---|")
        for mid, entry in active_in_layer:
            if entry["source"] in ("modrinth", "github"):
                lentry = lock_mods.get(mid, {})
                title = lentry.get("title", mid)
                ver = lentry.get("version_number", "-")
                src = entry["source"]
            else:
                title = entry.get("title", mid)
                ver = entry.get("version", "-")
                src = entry["source"]
            note = entry.get("note", "")
            lines.append(f"| `{mid}` | {title} | `{src}` | `{entry['side']}` | `{ver}` | {note} |")
        lines.append("")

    pending = [(mid, e) for mid, e in sorted(mods.items()) if e["status"] != "active"]
    if pending:
        lines.append(f"## 待发布 / 待作者确认清单 ({len(pending)})")
        lines.append("")
        lines.append("| ID | 层级 | 状态 | 端侧 | 备注 |")
        lines.append("|---|---|---|---|---|")
        for mid, entry in pending:
            lines.append(f"| `{mid}` | `{entry['layer']}` | `{entry['status']}` | `{entry['side']}` | {entry.get('note', '')} |")
        lines.append("")

    dest.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"[MODLIST] Wrote {dest}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Hex BigPack client/server artifacts")
    parser.add_argument("--client", action="store_true", help="Build client .mrpack")
    parser.add_argument("--server", action="store_true", help="Build server .zip")
    parser.add_argument("--download-server-jars", action="store_true", help="Embed downloaded jars into server zip")
    parser.add_argument(
        "--with-auto-update",
        action="store_true",
        help="Also emit full client/server packs bundled with unsup.jar and unsup.ini",
    )
    parser.add_argument("--layers", help="Comma-separated layer subset (e.g., L0,L1,L2)")
    parser.add_argument("--skip-blocked", action="store_true", help="Skip mods blocked by pending dependencies")
    parser.add_argument("--write-modlist", action="store_true", help="Generate MODLIST.md")
    parser.add_argument("--out-dir", default="dist", help="Output directory relative to repo root")
    args = parser.parse_args()

    meta, mods = load_layers()
    lock_mods = load_lock().get("mods", {})

    layers_filter: set[str] | None = None
    suffix = ""
    if args.layers:
        layers_filter = {x.strip() for x in args.layers.split(",") if x.strip()}
        invalid = layers_filter - set(VALID_LAYERS)
        if invalid:
            print(f"Invalid layers: {sorted(invalid)}", file=sys.stderr)
            return 2
        ordered = [l for l in VALID_LAYERS if l in layers_filter]
        suffix = "-" + "-".join(ordered)

    selected = select_mods(mods, layers_filter, args.skip_blocked)
    include_global_packs = layers_filter is None or "L4" in layers_filter
    out_dir = REPO_ROOT / args.out_dir
    base_name = f"hex-bigpack-{meta['pack_version']}{suffix}"

    unsup_jar: pathlib.Path | None = None
    unsup_ini: str | None = None
    if args.with_auto_update and (args.client or args.server):
        unsup_jar = fetch_unsup_jar()
        unsup_ini = render_unsup_ini(meta, pack_path="pack")

    if args.client:
        build_client_mrpack(meta, selected, lock_mods, out_dir / f"{base_name}-client.mrpack", include_global_packs)
        if unsup_jar is not None and unsup_ini is not None:
            build_client_mrpack(
                meta,
                selected,
                lock_mods,
                out_dir / f"{base_name}-client-auto-update.mrpack",
                include_global_packs,
                unsup_jar=unsup_jar,
                unsup_ini=unsup_ini,
            )
    if args.server:
        build_server_zip(
            meta,
            selected,
            lock_mods,
            out_dir / f"{base_name}-server.zip",
            args.download_server_jars,
            include_global_packs,
        )
        if unsup_jar is not None and unsup_ini is not None:
            build_server_zip(
                meta,
                selected,
                lock_mods,
                out_dir / f"{base_name}-server-auto-update.zip",
                args.download_server_jars,
                include_global_packs,
                unsup_jar=unsup_jar,
                unsup_ini=unsup_ini,
            )
    if args.write_modlist:
        write_modlist_md(meta, mods, lock_mods, REPO_ROOT / "MODLIST.md")

    if not (args.client or args.server or args.write_modlist):
        parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
