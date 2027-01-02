"""Shared helpers for Hex BigPack manifest, lockfile, and packwiz index."""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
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
DIST_DIR = REPO_ROOT / "dist"

VALID_LAYERS = ("L0", "L1", "L2", "L3", "L4")
VALID_SIDES = ("both", "client", "server")
VALID_SOURCES = ("modrinth", "github", "local", "override-temp")
VALID_STATUSES = ("active", "pending-publish", "pending-author", "watch")

# Cloudflare Pages / Workers Static Assets Free hard per-file and total-file limits
MAX_STATIC_FILE_BYTES = 25 * 1024 * 1024
MAX_STATIC_FILE_COUNT = 20_000

# Verified official unsup v1.3.0 release artifact (Modrinth Rqwcr9qN / repo.sleeping.town diy.y2k:unsup:1.3.0)
UNSUP_VERSION = "1.3.0"
UNSUP_UID = "diy.y2k.unsup"
UNSUP_GROUP = "diy.y2k"
UNSUP_URL = "https://cdn.modrinth.com/data/Rqwcr9qN/versions/ln9kxlnE/unsup-1.3.0.jar"
UNSUP_FALLBACK_URL = "https://repo.sleeping.town/diy/y2k/unsup/1.3.0/unsup-1.3.0.jar"
UNSUP_SHA512 = (
    "dab309c05244f71f54c147e200f49776f456d999454cdeb8b6252f317e8a5076"
    "5172e20467639d565eebefa0971496328859c9c30c3569ecbaf9e35b3a938acd"
)

CLIENT_ONLY_MOD_IDS = frozenset({
    "auth-me",
    "backpackdisplay",
    "chat-heads",
    "controlling",
    "customskinloader",
    "default-options",
    "dimension-leak-fix",
    "eating-animation",
    "emitrades",
    "entityculling",
    "fps-reducer",
    "hex-spellwheel",
    "hexcessible",
    "indium",
    "iris",
    "jecharacters",
    "modernkeybinding",
    "modmenu",
    "mouse-tweaks",
    "no-chat-restrictions",
    "reeses-sodium-options",
    "scribble",
    "searchables",
    "sodium",
    "sodium-extra",
    "sodiumdynamiclights",
    "sodiumoptionsapi",
    "tooltipfix",
    "xaeros-minimap",
    "xaeros-world-map",
    "xaerominimap",
    "xaeroworldmap",
})

# Personal, launcher-specific, or stale backup paths that must never be shipped in overrides/
BANNED_OVERRIDE_TOKENS = (
    "pcl/",
    "options.txt",
    "almightly_staff/ide/",
    "usernamecache.json",
    "sodium-fingerprint.json",
    "xaeropatreon.txt",
    ".toml.bak",
    "overevaluate-1.0.0-b220e5e.jar",
    "greatspellfix.toml",
)

USER_AGENT = "xm1221-hex-bigpack/2.0 (https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221)"


def sha1_bytes(data: bytes) -> str:
    return hashlib.sha1(data).hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha512_bytes(data: bytes) -> str:
    return hashlib.sha512(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    return sha256_bytes(path.read_bytes())


def sha512_file(path: pathlib.Path) -> str:
    return sha512_bytes(path.read_bytes())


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


def compute_index_entries(root_dir: pathlib.Path, excluded: set[str] | None = None) -> list[dict[str, Any]]:
    skip = excluded if excluded is not None else {"pack.toml", "index.toml", ".packwizignore", "unsup.sig"}
    entries: list[dict[str, Any]] = []
    for path in sorted(root_dir.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root_dir).as_posix()
        if rel in skip:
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


def compute_pack_index_entries() -> list[dict[str, Any]]:
    return compute_index_entries(PACK_DIR)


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


def write_packwiz_index(root_dir: pathlib.Path, meta: dict[str, Any]) -> str:
    entries = compute_index_entries(root_dir)
    index_path = root_dir / "index.toml"
    pack_path = root_dir / "pack.toml"
    index_path.write_text(render_index_toml(entries), encoding="utf-8", newline="\n")
    index_hash = sha256_bytes(index_path.read_bytes())
    pack_path.write_text(render_pack_toml(meta, index_hash), encoding="utf-8", newline="\n")
    return index_hash


def refresh_packwiz_index(meta: dict[str, Any]) -> str:
    return write_packwiz_index(PACK_DIR, meta)


def fetch_unsup_jar() -> pathlib.Path:
    """Download and verify official unsup jar (cached under .cache/)."""
    cached = CACHE_DIR / f"unsup-{UNSUP_VERSION}.jar"
    if cached.exists() and sha512_bytes(cached.read_bytes()) == UNSUP_SHA512:
        return cached

    last_err: Exception | None = None
    for url in (UNSUP_URL, UNSUP_FALLBACK_URL):
        try:
            print(f"[UNSUP] Downloading {url} ...")
            data = http_download(url, cached, timeout=60)
            actual = sha512_bytes(data)
            if actual != UNSUP_SHA512:
                cached.unlink(missing_ok=True)
                raise RuntimeError(f"SHA-512 mismatch for {url}: {actual}")
            return cached
        except Exception as exc:
            last_err = exc
            print(f"[UNSUP] Failed {url}: {exc}", file=sys.stderr)
    raise RuntimeError(f"Could not download verified unsup-{UNSUP_VERSION}.jar: {last_err}")


def render_unsup_ini(meta: dict[str, Any], *, pack_path: str = "pack", label: str = "") -> str:
    domain = str(meta["pack_domain"])
    pack_name = str(meta["pack_name"]) + (f"（{label}）" if label else "")
    return "\n".join([
        "version=1",
        "preset=minecraft",
        "behavior=semi",
        "source_format=packwiz",
        f"source=https://{domain}/{pack_path}/pack.toml",
        "",
        "[branding]",
        f"modpack_name={pack_name}",
        "",
        "[colors]",
        "background=FFFFFF",
        "title=1D1B20",
        "subtitle=49454F",
        "progress=0EA5E9",
        "progress_track=E0F2FE",
        "dialog=1D1B20",
        "button=0077CC",
        "button_text=FFFFFF",
        "question=7C3AED",
        "info=0EA5E9",
        "warning=B45309",
        "error=B3261E",
        "",
    ])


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
