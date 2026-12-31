#!/usr/bin/env python3
"""Synchronize active Modrinth entries from manifest/layers.toml into pack/mods/*.pw.toml."""

from __future__ import annotations

import argparse
import sys
import urllib.parse
from typing import Any

from pack_lib import (
    MODS_DIR,
    http_get_json,
    load_layers,
    load_lock,
    refresh_packwiz_index,
    render_pw_toml,
    save_lock,
)


def pick_version(
    modrinth_id: str,
    mc_version: str,
    pinned_version_id: str | None,
) -> dict[str, Any]:
    if pinned_version_id:
        return http_get_json(f"https://api.modrinth.com/v2/version/{pinned_version_id}")

    loaders = urllib.parse.quote('["fabric"]')
    gvs = urllib.parse.quote(f'["{mc_version}"]')
    url = f"https://api.modrinth.com/v2/project/{modrinth_id}/version?loaders={loaders}&game_versions={gvs}"
    versions = http_get_json(url)
    if not versions:
        raise RuntimeError(f"No Modrinth versions found for {modrinth_id} ({mc_version} fabric)")
    return versions[0]


def pick_primary_file(version_obj: dict[str, Any]) -> dict[str, Any]:
    files = version_obj.get("files", [])
    for f in files:
        if f.get("primary") and f.get("filename", "").endswith(".jar"):
            return f
    for f in files:
        if f.get("filename", "").endswith(".jar"):
            return f
    if files:
        return files[0]
    raise RuntimeError(f"Version {version_obj.get('id')} has no downloadable files")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync active mods from manifest/layers.toml")
    parser.add_argument("--only", help="Comma-separated mod IDs to sync")
    parser.add_argument("--first-party-only", action="store_true", help="Only sync first_party=true mods")
    parser.add_argument("--dry-run", action="store_true", help="Fetch metadata without writing files")
    args = parser.parse_args()

    meta, mods = load_layers()
    mc_version = meta["mc"]
    only_set = {x.strip() for x in args.only.split(",") if x.strip()} if args.only else None

    lock = load_lock()
    lock_mods: dict[str, Any] = dict(lock.get("mods", {}))

    MODS_DIR.mkdir(parents=True, exist_ok=True)
    active_ids = {
        mid for mid, entry in mods.items()
        if entry.get("status") == "active" and entry.get("source") in ("modrinth", "github")
    }

    synced_count = 0
    for mid, entry in sorted(mods.items()):
        if entry.get("status") != "active":
            continue
        if entry.get("source") != "modrinth":
            continue
        if only_set is not None and mid not in only_set:
            continue
        if args.first_party_only and not entry.get("first_party", False):
            continue

        mr_ref = entry.get("modrinth_id")
        if not mr_ref:
            raise RuntimeError(f"Active Modrinth mod '{mid}' is missing modrinth_id")

        proj = http_get_json(f"https://api.modrinth.com/v2/project/{mr_ref}")
        ver = pick_version(proj["id"], mc_version, entry.get("version_id"))
        finfo = pick_primary_file(ver)

        required_deps = [
            dep["project_id"]
            for dep in ver.get("dependencies", [])
            if dep.get("dependency_type") == "required" and dep.get("project_id")
        ]

        pw_content = render_pw_toml(
            name=proj.get("title") or mid,
            filename=finfo["filename"],
            side=entry["side"],
            url=finfo["url"],
            sha512=finfo["hashes"]["sha512"],
            mod_id=proj["id"],
            version_id=ver["id"],
        )

        pw_path = MODS_DIR / f"{mid}.pw.toml"
        if not args.dry_run:
            pw_path.write_text(pw_content, encoding="utf-8", newline="\n")

        lock_mods[mid] = {
            "layer": entry["layer"],
            "side": entry["side"],
            "project_id": proj["id"],
            "slug": proj.get("slug", mid),
            "title": proj.get("title", mid),
            "version_id": ver["id"],
            "version_number": ver["version_number"],
            "version_type": ver.get("version_type", "release"),
            "filename": finfo["filename"],
            "url": finfo["url"],
            "sha1": finfo["hashes"]["sha1"],
            "sha512": finfo["hashes"]["sha512"],
            "size": finfo["size"],
            "required_deps": required_deps,
        }
        synced_count += 1
        print(
            f"[SYNC] {mid:24s} {entry['layer']} {entry['side']:6s} "
            f"-> {ver['version_number']} ({ver.get('version_type')})"
        )

    # Prune lock entries and .pw.toml files no longer active
    for stale_id in list(lock_mods):
        if stale_id not in active_ids:
            lock_mods.pop(stale_id, None)
    for pw_file in list(MODS_DIR.glob("*.pw.toml")):
        pw_id = pw_file.name[: -len(".pw.toml")]
        if pw_id not in active_ids:
            print(f"[PRUNE] {pw_file.name}")
            if not args.dry_run:
                pw_file.unlink()

    if not args.dry_run:
        save_lock({"mods": lock_mods})
        index_hash = refresh_packwiz_index(meta)
        print(f"\nSynced {synced_count} mods. Refreshed pack/index.toml (sha256={index_hash[:12]}...).")

    # Dependency audit across active lock entries
    known_project_ids: dict[str, str] = {}
    for mid, lentry in lock_mods.items():
        if lentry.get("project_id"):
            known_project_ids[lentry["project_id"]] = mid
        if lentry.get("slug"):
            known_project_ids[lentry["slug"]] = mid
    for mid, entry in mods.items():
        if entry.get("modrinth_id"):
            known_project_ids.setdefault(entry["modrinth_id"], mid)

    missing_deps: list[tuple[str, str, str]] = []
    for mid, lentry in sorted(lock_mods.items()):
        for dep_pid in lentry.get("required_deps", []):
            dep_mid = known_project_ids.get(dep_pid)
            if dep_mid is None:
                dep_proj = http_get_json(f"https://api.modrinth.com/v2/project/{dep_pid}")
                missing_deps.append((mid, dep_pid, f"{dep_proj['slug']} ({dep_proj['title']})"))
            elif mods.get(dep_mid, {}).get("status") != "active":
                dep_status = mods.get(dep_mid, {}).get("status")
                if dep_mid not in mods.get(mid, {}).get("requires", []):
                    print(f"[WARN] {mid} depends on {dep_mid} (status={dep_status}) — consider adding requires=[\"{dep_mid}\"]")

    if missing_deps:
        print("\n[MISSING REQUIRED MODRINTH DEPS]")
        for parent, dep_pid, desc in missing_deps:
            print(f"  - {parent} requires {dep_pid}: {desc}")
    else:
        print("Dependency audit: all Modrinth required dependencies accounted for.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
