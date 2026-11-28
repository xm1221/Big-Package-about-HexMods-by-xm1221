#!/usr/bin/env python3
"""Validate Hex BigPack v2 layered manifest, packwiz files, side tags, and overrides hygiene."""

from __future__ import annotations

import sys
import tomllib

from pack_lib import (
    BANNED_OVERRIDE_TOKENS,
    CLIENT_ONLY_MOD_IDS,
    INDEX_TOML_PATH,
    MODS_DIR,
    OVERRIDES_DIR,
    PACK_TOML_PATH,
    VALID_LAYERS,
    VALID_SIDES,
    VALID_SOURCES,
    VALID_STATUSES,
    compute_pack_index_entries,
    load_layers,
    load_lock,
    resolve_blocked_mods,
    sha256_bytes,
)


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    meta, mods = load_layers()
    lock = load_lock().get("mods", {})

    for key in ("mc", "fabric_loader", "hexcasting", "java", "pack_name", "pack_version", "author"):
        if key not in meta:
            errors.append(f"manifest/layers.toml [meta] missing required key '{key}'")

    active_pw_ids: set[str] = set()
    override_temp_ids: set[str] = set()

    for mid, entry in sorted(mods.items()):
        layer = entry.get("layer")
        side = entry.get("side")
        source = entry.get("source")
        status = entry.get("status")

        if layer not in VALID_LAYERS:
            errors.append(f"[{mid}] invalid layer={layer!r}")
        if side not in VALID_SIDES:
            errors.append(f"[{mid}] invalid side={side!r}")
        if source not in VALID_SOURCES:
            errors.append(f"[{mid}] invalid source={source!r}")
        if status not in VALID_STATUSES:
            errors.append(f"[{mid}] invalid status={status!r}")

        if mid in CLIENT_ONLY_MOD_IDS and side != "client":
            errors.append(f"[{mid}] known client-only mod must have side='client', got {side!r}")

        if status == "active":
            if source == "modrinth":
                if not entry.get("modrinth_id"):
                    errors.append(f"[{mid}] active modrinth mod missing modrinth_id")
                active_pw_ids.add(mid)
            elif source == "github":
                active_pw_ids.add(mid)
            elif source == "override-temp":
                override_temp_ids.add(mid)
                if not entry.get("note"):
                    errors.append(f"[{mid}] override-temp mod must provide a non-empty note")
        elif source == "override-temp":
            override_temp_ids.add(mid)

        for req in entry.get("requires", []):
            if req not in mods:
                errors.append(f"[{mid}] requires unknown mod '{req}'")

    # Check pack/mods/*.pw.toml <-> active manifest entries
    pw_files = (
        {p.name[: -len(".pw.toml")]: p for p in MODS_DIR.glob("*.pw.toml")}
        if MODS_DIR.exists()
        else {}
    )
    for mid in sorted(active_pw_ids - set(pw_files)):
        errors.append(f"Missing pack/mods/{mid}.pw.toml for active mod '{mid}'")
    for mid in sorted(set(pw_files) - active_pw_ids):
        errors.append(f"Untracked/inactive pack/mods/{mid}.pw.toml (not active in manifest/layers.toml)")

    for mid, pw_path in sorted(pw_files.items()):
        pw_data = tomllib.loads(pw_path.read_text(encoding="utf-8"))
        expected_side = mods.get(mid, {}).get("side")
        if expected_side and pw_data.get("side") != expected_side:
            errors.append(f"pack/mods/{mid}.pw.toml side={pw_data.get('side')!r} != layers.toml {expected_side!r}")
        lentry = lock.get(mid)
        if not lentry:
            errors.append(f"manifest/lock.json missing active mod '{mid}'")
        else:
            pw_hash = pw_data.get("download", {}).get("hash")
            if pw_hash != lentry.get("sha512"):
                errors.append(f"manifest/lock.json sha512 mismatch for '{mid}'")

    # Check overrides/mods/*.jar hygiene
    override_mods_dir = OVERRIDES_DIR / "mods"
    if override_mods_dir.exists():
        jars = [p for p in override_mods_dir.glob("*.jar") if not p.name.endswith(".local.jar")]
        if jars and not override_temp_ids:
            errors.append(f"Found untracked jar(s) in pack/overrides/mods/: {[j.name for j in jars]}")
        for j in jars:
            if not any(j.stem.lower().startswith(oid.lower()) for oid in override_temp_ids):
                errors.append(f"Untracked overrides/mods jar '{j.name}' (no matching override-temp entry)")

    # Check banned legacy/personal files under pack/overrides
    if OVERRIDES_DIR.exists():
        for p in OVERRIDES_DIR.rglob("*"):
            rel_lower = p.relative_to(OVERRIDES_DIR).as_posix().lower()
            for token in BANNED_OVERRIDE_TOKENS:
                if token in rel_lower:
                    errors.append(f"Banned legacy/personal override path detected: pack/overrides/{rel_lower}")

    # Check index.toml and pack.toml consistency
    if not INDEX_TOML_PATH.exists():
        errors.append("Missing pack/index.toml")
    else:
        index_data = tomllib.loads(INDEX_TOML_PATH.read_text(encoding="utf-8"))
        recorded = {
            f["file"]: (f["hash"], bool(f.get("metafile", False)))
            for f in index_data.get("files", [])
        }
        actual = {
            e["file"]: (e["hash"], bool(e.get("metafile", False)))
            for e in compute_pack_index_entries()
        }
        if recorded != actual:
            missing = sorted(set(actual) - set(recorded))
            extra = sorted(set(recorded) - set(actual))
            changed = sorted(k for k in set(actual) & set(recorded) if actual[k] != recorded[k])
            errors.append(
                f"pack/index.toml is out of sync with disk "
                f"(missing={missing[:5]}, extra={extra[:5]}, changed={changed[:5]})"
            )
        if not PACK_TOML_PATH.exists():
            errors.append("Missing pack/pack.toml")
        else:
            pack_data = tomllib.loads(PACK_TOML_PATH.read_text(encoding="utf-8"))
            actual_idx_hash = sha256_bytes(INDEX_TOML_PATH.read_bytes())
            if pack_data.get("index", {}).get("hash") != actual_idx_hash:
                errors.append("pack/pack.toml [index].hash does not match sha256(pack/index.toml)")

    # Informational report for pending / blocked items
    blocked = resolve_blocked_mods(mods)
    pending_items = [
        (mid, entry["status"], entry.get("note", ""))
        for mid, entry in sorted(mods.items())
        if entry.get("status") in ("pending-publish", "pending-author")
    ]
    if pending_items:
        warnings.append(f"Pending mods ({len(pending_items)}): " + ", ".join(m[0] for m in pending_items))
    blocked_active = {mid: bl for mid, bl in blocked.items() if bl and mods[mid].get("status") == "active"}
    if blocked_active:
        warnings.append(
            "Active mods blocked by pending dependencies (use --skip-blocked for smoke/CI): "
            + ", ".join(f"{mid}<-{bl}" for mid, bl in sorted(blocked_active.items()))
        )

    for w in warnings:
        print(f"[INFO] {w}")

    if errors:
        print("\n[VALIDATION FAILED]")
        for err in errors:
            print(f"  ERROR: {err}")
        return 1

    print(f"\nValidation passed: {len(active_pw_ids)} active mods across L0-L4, 0 errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
