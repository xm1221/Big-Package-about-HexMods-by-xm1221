"""Shared helpers for Hex BigPack v2 manifest, lockfile, and packwiz index."""

from __future__ import annotations

import hashlib
import json
import pathlib
import tomllib
import urllib.request
from typing import Any

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK_DIR = REPO_ROOT / "pack"
MODS_DIR = PACK_DIR / "mods"
OVERRIDES_DIR = PACK_DIR / "overrides"
MANIFEST_DIR = REPO_ROOT / "manifest"
LAYERS_PATH = MANIFEST_DIR / "layers.toml"
LOCK_PATH = MANIFEST_DIR / "lock.json"
PACK_TOML_PATH = PACK_DIR / "pack.toml"
INDEX_TOML_PATH = PACK_DIR / "index.toml"
CACHE_DIR = REPO_ROOT / ".cache"

VALID_LAYERS = ("L0", "L1", "L2", "L3", "L4")
VALID_SIDES = ("both", "client", "server")
VALID_SOURCES = ("modrinth", "github", "override-temp")
VALID_STATUSES = ("active", "pending-publish", "pending-author", "watch")

CLIENT_ONLY_MOD_IDS = frozenset({
    "sodium",
    "iris",
    "reeses-sodium-options",
    "sodium-extra",
    "sodiumdynamiclights",
    "sodiumoptionsapi",
    "entityculling",
    "jecharacters",
    "xaerominimap",
    "xaeroworldmap",
    "modernkeybinding",
    "modmenu",
    "customskinloader",
    "backpackdisplay",
    "hex-spellwheel",
    "hexcessible",
    "hexanime",
    "playeranimator",
    "mcwifipnp",
})

BANNED_OVERRIDE_TOKENS = (
    "aether",
    "minecells",
    "connector",
    "embeddium",
    "minihud",
    "pcl",
    "ftbquests",
    "kubejs",
    "worldreloader",
    "options.txt",
)

USER_AGENT = "xm1221-hex-bigpack/2.0 (https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221)"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha512_bytes(data: bytes) -> str:
    return hashlib.sha512(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    return sha256_bytes(path.read_bytes())


def http_get_json(url: str, timeout: int = 30) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_download(url: str, dest: pathlib.Path, timeout: int = 60) -> bytes:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
    dest.write_bytes(data)
    return data


def load_layers() -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    data = tomllib.loads(LAYERS_PATH.read_text(encoding="utf-8"))
    meta = data.get("meta", {})
    mods = data.get("mods", {})
    return meta, mods


def load_lock() -> dict[str, Any]:
    if not LOCK_PATH.exists():
        return {"mods": {}}
    return json.loads(LOCK_PATH.read_text(encoding="utf-8"))


def save_lock(lock: dict[str, Any]) -> None:
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    ordered = {"mods": {k: lock["mods"][k] for k in sorted(lock.get("mods", {}))}}
    LOCK_PATH.write_text(json.dumps(ordered, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def toml_str(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def render_pw_toml(
    *,
    name: str,
    filename: str,
    side: str,
    url: str,
    sha512: str,
    mod_id: str | None = None,
    version_id: str | None = None,
) -> str:
    lines = [
        f"name = {toml_str(name)}",
        f"filename = {toml_str(filename)}",
        f"side = {toml_str(side)}",
        "",
        "[download]",
        f"url = {toml_str(url)}",
        'hash-format = "sha512"',
        f"hash = {toml_str(sha512)}",
    ]
    if mod_id and version_id:
        lines.extend([
            "",
            "[update]",
            "[update.modrinth]",
            f"mod-id = {toml_str(mod_id)}",
            f"version = {toml_str(version_id)}",
        ])
    return "\n".join(lines) + "\n"


def compute_pack_index_entries() -> list[dict[str, Any]]:
    excluded = {"pack.toml", "index.toml", ".packwizignore"}
    entries: list[dict[str, Any]] = []
    for path in sorted(PACK_DIR.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(PACK_DIR).as_posix()
        if rel in excluded:
            continue
        if rel.endswith(".local.jar"):
            continue
        entry: dict[str, Any] = {
            "file": rel,
            "hash": sha256_file(path),
        }
        if rel.startswith("mods/") and rel.endswith(".pw.toml"):
            entry["metafile"] = True
        entries.append(entry)
    entries.sort(key=lambda e: e["file"])
    return entries


def render_index_toml(entries: list[dict[str, Any]]) -> str:
    lines = ['hash-format = "sha256"']
    for entry in entries:
        lines.append("")
        lines.append("[[files]]")
        lines.append(f"file = {toml_str(entry['file'])}")
        lines.append(f"hash = {toml_str(entry['hash'])}")
        if entry.get("metafile"):
            lines.append("metafile = true")
    return "\n".join(lines) + "\n"


def render_pack_toml(meta: dict[str, Any], index_hash: str) -> str:
    lines = [
        f"name = {toml_str(meta['pack_name'])}",
        f"author = {toml_str(meta['author'])}",
        f"version = {toml_str(meta['pack_version'])}",
        'pack-format = "packwiz:1.1.0"',
        "",
        "[index]",
        'file = "index.toml"',
        'hash-format = "sha256"',
        f"hash = {toml_str(index_hash)}",
        "",
        "[versions]",
        f"fabric = {toml_str(meta['fabric_loader'])}",
        f"minecraft = {toml_str(meta['mc'])}",
    ]
    return "\n".join(lines) + "\n"


def refresh_packwiz_index(meta: dict[str, Any]) -> str:
    entries = compute_pack_index_entries()
    index_text = render_index_toml(entries)
    INDEX_TOML_PATH.write_text(index_text, encoding="utf-8", newline="\n")
    index_hash = sha256_bytes(INDEX_TOML_PATH.read_bytes())
    pack_text = render_pack_toml(meta, index_hash)
    PACK_TOML_PATH.write_text(pack_text, encoding="utf-8", newline="\n")
    return index_hash


def resolve_blocked_mods(mods: dict[str, dict[str, Any]]) -> dict[str, list[str]]:
    """Return mapping of mod_id -> list of non-active transitive `requires` blockers."""
    memo: dict[str, list[str]] = {}

    def blockers_for(mod_id: str, visiting: set[str]) -> list[str]:
        if mod_id in memo:
            return memo[mod_id]
        if mod_id in visiting:
            return []
        visiting.add(mod_id)
        found: list[str] = []
        for req in mods.get(mod_id, {}).get("requires", []):
            req_entry = mods.get(req)
            if req_entry is None:
                found.append(f"{req}(missing)")
            elif req_entry.get("status") != "active":
                found.append(f"{req}({req_entry.get('status')})")
            else:
                found.extend(blockers_for(req, visiting))
        visiting.remove(mod_id)
        deduped = list(dict.fromkeys(found))
        memo[mod_id] = deduped
        return deduped

    return {mid: blockers_for(mid, set()) for mid in mods}
