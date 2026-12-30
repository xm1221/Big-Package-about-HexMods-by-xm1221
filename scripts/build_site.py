#!/usr/bin/env python3
"""Build Cloudflare static distribution site (dist/) for Hex BigPack + unsup v1.3.0."""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import shutil
import sys
import zipfile

from pack_lib import (
    CACHE_DIR,
    DIST_DIR,
    MAX_STATIC_FILE_BYTES,
    MAX_STATIC_FILE_COUNT,
    MODS_DIR,
    OVERRIDES_DIR,
    UNSUP_FALLBACK_URL,
    UNSUP_GROUP,
    UNSUP_SHA512,
    UNSUP_UID,
    UNSUP_URL,
    UNSUP_VERSION,
    http_download,
    load_layers,
    sha1_bytes,
    sha256_bytes,
    sha512_bytes,
    write_packwiz_index,
)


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


def render_unsup_ini(meta: dict[str, object]) -> str:
    domain = str(meta["pack_domain"])
    pack_name = str(meta["pack_name"])
    return "\n".join([
        "version=1",
        "preset=minecraft",
        "behavior=semi",
        "source_format=packwiz",
        f"source=https://{domain}/pack/pack.toml",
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


def render_headers() -> str:
    return "\n".join([
        "/pack/pack.toml",
        "  Cache-Control: no-cache, no-store, must-revalidate",
        "",
        "/pack/index.toml",
        "  Cache-Control: no-cache, no-store, must-revalidate",
        "",
        "/pack/unsup.sig",
        "  Cache-Control: no-cache, no-store, must-revalidate",
        "",
        "/pack/mods/*.pw.toml",
        "  Cache-Control: public, max-age=300",
        "",
        "/pack/mods/*.jar",
        "  Cache-Control: public, max-age=86400, immutable",
        "",
        "/downloads/*",
        "  Cache-Control: public, max-age=3600",
        "",
        "/maven/*",
        "  Cache-Control: public, max-age=86400, immutable",
        "",
    ])


def render_prism_patch(domain: str) -> str:
    patch = {
        "formatVersion": 1,
        "name": "unsup",
        "uid": UNSUP_UID,
        "version": UNSUP_VERSION,
        "+agents": [
            {
                "name": f"{UNSUP_GROUP}:unsup:{UNSUP_VERSION}",
                "url": f"https://{domain}/maven",
            }
        ],
    }
    return json.dumps(patch, indent=2, ensure_ascii=False) + "\n"


def render_mmc_pack(meta: dict[str, object]) -> str:
    mc = str(meta["mc"])
    loader = str(meta["fabric_loader"])
    obj = {
        "components": [
            {
                "cachedName": "Minecraft",
                "cachedVersion": mc,
                "important": True,
                "uid": "net.minecraft",
                "version": mc,
            },
            {
                "cachedName": "Intermediary Mappings",
                "cachedRequires": [{"equals": mc, "uid": "net.minecraft"}],
                "cachedVersion": mc,
                "cachedVolatile": True,
                "dependencyOnly": True,
                "uid": "net.fabricmc.intermediary",
                "version": mc,
            },
            {
                "cachedName": "Fabric Loader",
                "cachedRequires": [{"uid": "net.fabricmc.intermediary"}],
                "cachedVersion": loader,
                "uid": "net.fabricmc.fabric-loader",
                "version": loader,
            },
            {
                "cachedName": "unsup",
                "cachedVersion": UNSUP_VERSION,
                "uid": UNSUP_UID,
                "version": UNSUP_VERSION,
            },
        ],
        "formatVersion": 1,
    }
    return json.dumps(obj, indent=2, ensure_ascii=False) + "\n"


def build_bootstrap_mrpack(
    meta: dict[str, object],
    unsup_jar: pathlib.Path,
    unsup_ini: str,
    out_path: pathlib.Path,
) -> None:
    index_obj = {
        "formatVersion": 1,
        "game": "minecraft",
        "versionId": f"{meta['pack_version']}-bootstrap",
        "name": f"{meta['pack_name']}（空壳引导包）",
        "summary": f"通过 unsup {UNSUP_VERSION} 自动同步（MC {meta['mc']} / Fabric {meta['fabric_loader']}）",
        "dependencies": {
            "minecraft": str(meta["mc"]),
            "fabric-loader": str(meta["fabric_loader"]),
        },
        "files": [],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("modrinth.index.json", json.dumps(index_obj, indent=2, ensure_ascii=False) + "\n")
        zout.write(unsup_jar, "overrides/unsup.jar")
        zout.writestr("overrides/unsup.ini", unsup_ini.encode("utf-8"))


def build_prism_zip(
    meta: dict[str, object],
    unsup_ini: str,
    out_path: pathlib.Path,
) -> None:
    domain = str(meta["pack_domain"])
    instance_cfg = "\n".join([
        "[General]",
        "ConfigVersion=1.2",
        "InstanceType=OneSix",
        f"name={meta['pack_name']} {meta['pack_version']}",
        "iconKey=default",
        "",
    ])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        zout.writestr("instance.cfg", instance_cfg.encode("utf-8"))
        zout.writestr("mmc-pack.json", render_mmc_pack(meta).encode("utf-8"))
        zout.writestr(f"patches/{UNSUP_UID}.json", render_prism_patch(domain).encode("utf-8"))
        zout.writestr(".minecraft/unsup.ini", unsup_ini.encode("utf-8"))


def render_index_html(meta: dict[str, object]) -> str:
    # Material 3 baseline dark scheme (seed #6750A4), M3 type scale and shape tokens.
    name = html.escape(str(meta["pack_name"]))
    version = html.escape(str(meta["pack_version"]))
    mc = html.escape(str(meta["mc"]))
    jvm_arg = "-javaagent:unsup.jar"

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <title>{name}</title>
  <style>
    :root {{
      --md-sys-color-primary: #0077CC;
      --md-sys-color-on-primary: #FFFFFF;
      --md-sys-color-secondary-container: #E0F2FE;
      --md-sys-color-on-secondary-container: #0C4A6E;
      --md-sys-color-surface: #FFFFFF;
      --md-sys-color-surface-container: rgba(246, 250, 255, 0.9);
      --md-sys-color-surface-container-highest: #EAF2FA;
      --md-sys-color-on-surface: #1A1D24;
      --md-sys-color-on-surface-variant: #475569;
      --md-sys-color-outline-variant: #D6E4F2;
      --gradient-title: linear-gradient(125deg, #7C3AED 0%, #0284C7 55%, #0EA5E9 100%);
      --gradient-accent: linear-gradient(135deg, #7C3AED 0%, #0077CC 70%, #0284C7 100%);
      --md-sys-shape-corner-medium: 12px;
      --md-sys-shape-corner-small: 8px;
      --md-sys-shape-corner-full: 9999px;
      --font: Roboto, system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
      --font-mono: "Roboto Mono", ui-monospace, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html {{
      min-height: 100%;
      background:
        radial-gradient(720px 420px at 14% 0%, rgba(124, 58, 237, 0.11), transparent 68%),
        radial-gradient(760px 440px at 88% 4%, rgba(56, 189, 248, 0.22), transparent 68%),
        radial-gradient(560px 360px at 65% 96%, rgba(34, 211, 238, 0.10), transparent 70%),
        var(--md-sys-color-surface);
    }}
    body {{
      margin: 0;
      background: transparent;
      color: var(--md-sys-color-on-surface);
      font-family: var(--font);
      -webkit-font-smoothing: antialiased;
    }}
    main {{
      max-width: 600px;
      margin: 0 auto;
      padding: 64px 24px;
    }}
    /* Headline Large */
    h1 {{
      margin: 0;
      font-size: 32px;
      line-height: 40px;
      font-weight: 600;
      background: var(--gradient-title);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      display: inline-block;
    }}
    /* Body Medium */
    .supporting {{
      margin: 8px 0 32px;
      font-size: 14px;
      line-height: 20px;
      letter-spacing: 0.25px;
      color: var(--md-sys-color-on-surface-variant);
    }}
    .actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    /* M3 common buttons: 40dp height, full corner, Label Large */
    .btn {{
      position: relative;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      height: 40px;
      padding: 0 24px;
      border: none;
      border-radius: var(--md-sys-shape-corner-full);
      font-family: inherit;
      font-size: 14px;
      line-height: 20px;
      font-weight: 500;
      letter-spacing: 0.1px;
      text-decoration: none;
      cursor: pointer;
      overflow: hidden;
    }}
    .btn::before {{
      content: "";
      position: absolute;
      inset: 0;
      background: currentColor;
      opacity: 0;
      transition: opacity 150ms;
    }}
    .btn:hover::before {{ opacity: 0.08; }}
    .btn:active::before {{ opacity: 0.12; }}
    .btn:focus-visible {{
      outline: 3px solid var(--md-sys-color-primary);
      outline-offset: 2px;
    }}
    .btn-filled {{
      background: var(--gradient-accent);
      color: var(--md-sys-color-on-primary);
      box-shadow: 0 4px 14px rgba(14, 165, 233, 0.28);
    }}
    .btn-tonal {{
      background: var(--md-sys-color-secondary-container);
      color: var(--md-sys-color-on-secondary-container);
    }}
    .card {{
      margin-top: 40px;
      padding: 16px;
      background: var(--md-sys-color-surface-container);
      border: 1px solid var(--md-sys-color-outline-variant);
      border-radius: var(--md-sys-shape-corner-medium);
    }}
    /* Title Medium */
    h2 {{
      margin: 0 0 8px;
      font-size: 16px;
      line-height: 24px;
      font-weight: 500;
      letter-spacing: 0.15px;
    }}
    /* Body Medium */
    .card p {{
      margin: 0 0 12px;
      font-size: 14px;
      line-height: 20px;
      letter-spacing: 0.25px;
      color: var(--md-sys-color-on-surface-variant);
    }}
    .card p:last-child {{ margin-bottom: 0; }}
    .field {{
      display: flex;
      align-items: center;
      gap: 8px;
      margin-bottom: 12px;
      padding: 4px 4px 4px 16px;
      background: var(--md-sys-color-surface-container-highest);
      border-radius: var(--md-sys-shape-corner-small);
    }}
    .field code {{
      flex: 1;
      font-family: var(--font-mono);
      font-size: 14px;
      color: var(--md-sys-color-on-surface);
      overflow-x: auto;
      white-space: nowrap;
    }}
    .btn-text {{
      background: transparent;
      color: var(--md-sys-color-primary);
      padding: 0 12px;
    }}
    footer {{
      margin-top: 24px;
      font-size: 12px;
      line-height: 16px;
      letter-spacing: 0.4px;
      color: var(--md-sys-color-on-surface-variant);
    }}
    footer a {{ color: var(--md-sys-color-primary); }}
  </style>
</head>
<body>
  <main>
    <h1>{name}</h1>
    <p class="supporting">Minecraft {mc} · Fabric · v{version}</p>

    <div class="actions">
      <a class="btn btn-filled" href="/downloads/bigpack.mrpack" download>下载 .mrpack</a>
      <a class="btn btn-tonal" href="/downloads/bigpack.zip" download>下载 .zip</a>
    </div>

    <section class="card">
      <h2>安装</h2>
      <p>导入启动器并开启版本隔离，然后在 JVM 参数中添加：</p>
      <div class="field">
        <code>{jvm_arg}</code>
        <button class="btn btn-text" type="button" data-copy="{jvm_arg}">复制</button>
      </div>
      <p>.zip 导入 Prism Launcher 时无需添加此参数。之后启动游戏会自动更新。</p>
    </section>

    <footer>
      找不到 unsup.jar？请开启版本隔离后重试。·
      <a href="https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221/issues">反馈问题</a>
    </footer>
  </main>
  <script>
    for (const btn of document.querySelectorAll('[data-copy]')) {{
      btn.addEventListener('click', async () => {{
        const text = btn.dataset.copy;
        try {{
          await navigator.clipboard.writeText(text);
        }} catch {{
          const ta = document.createElement('textarea');
          ta.value = text;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand('copy');
          ta.remove();
        }}
        btn.textContent = '已复制';
        setTimeout(() => {{ btn.textContent = '复制'; }}, 1500);
      }});
    }}
  </script>
</body>
</html>
"""


def enforce_static_limits(dist_dir: pathlib.Path) -> tuple[int, int, tuple[str, int]]:
    file_count = 0
    total_bytes = 0
    largest: tuple[str, int] = ("", 0)
    oversized: list[tuple[str, int]] = []

    for p in sorted(dist_dir.rglob("*")):
        if not p.is_file():
            continue
        sz = p.stat().st_size
        rel = p.relative_to(dist_dir).as_posix()
        file_count += 1
        total_bytes += sz
        if sz > largest[1]:
            largest = (rel, sz)
        if sz >= MAX_STATIC_FILE_BYTES:
            oversized.append((rel, sz))

    if oversized:
        details = "\n".join(f"  - {rel}: {sz / 1024 / 1024:.2f} MiB" for rel, sz in oversized)
        raise RuntimeError(f"Static file size gate failed (>= 25 MiB):\n{details}")
    if file_count >= MAX_STATIC_FILE_COUNT:
        raise RuntimeError(f"Static file count gate failed: {file_count} >= {MAX_STATIC_FILE_COUNT}")
    return file_count, total_bytes, largest


def main() -> int:
    parser = argparse.ArgumentParser(description="Build dist/ static site for Cloudflare + unsup")
    parser.add_argument("--out-dir", default=str(DIST_DIR), help="Output directory (default: dist/)")
    parser.add_argument("--clean", action="store_true", default=True, help="Clean output directory first")
    parser.add_argument("--no-clean", dest="clean", action="store_false")
    args = parser.parse_args()

    meta, mods = load_layers()
    domain = str(meta["pack_domain"])
    out_dir = pathlib.Path(args.out_dir).resolve()

    if args.clean and out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Assemble flattened packwiz root at dist/pack/
    dist_pack = out_dir / "pack"
    (dist_pack / "mods").mkdir(parents=True, exist_ok=True)

    for pw in sorted(MODS_DIR.glob("*.pw.toml")):
        shutil.copy2(pw, dist_pack / "mods" / pw.name)

    if OVERRIDES_DIR.exists():
        for p in sorted(OVERRIDES_DIR.rglob("*")):
            if not p.is_file() or p.name.endswith(".local.jar"):
                continue
            rel = p.relative_to(OVERRIDES_DIR)
            dest = dist_pack / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)

    idx_hash = write_packwiz_index(dist_pack, meta)
    print(f"[SITE] Assembled dist/pack/ (index sha256={idx_hash[:12]}...)")

    # 2. Fetch verified unsup.jar & populate self-hosted downloads + Maven mirror
    unsup_jar = fetch_unsup_jar()
    unsup_bytes = unsup_jar.read_bytes()
    unsup_ini = render_unsup_ini(meta)

    downloads_dir = out_dir / "downloads"
    downloads_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(unsup_jar, downloads_dir / "unsup.jar")
    (downloads_dir / "unsup.ini").write_text(unsup_ini, encoding="utf-8", newline="\n")

    maven_dir = out_dir / "maven" / Path_from_group(UNSUP_GROUP) / "unsup" / UNSUP_VERSION
    maven_dir.mkdir(parents=True, exist_ok=True)
    jar_name = f"unsup-{UNSUP_VERSION}.jar"
    shutil.copy2(unsup_jar, maven_dir / jar_name)
    (maven_dir / f"{jar_name}.sha1").write_text(sha1_bytes(unsup_bytes), encoding="ascii")
    (maven_dir / f"{jar_name}.sha256").write_text(sha256_bytes(unsup_bytes), encoding="ascii")
    (maven_dir / f"{jar_name}.sha512").write_text(UNSUP_SHA512, encoding="ascii")

    # 3. Build bootstrap packs
    build_bootstrap_mrpack(meta, unsup_jar, unsup_ini, downloads_dir / "bigpack.mrpack")
    build_prism_zip(meta, unsup_ini, downloads_dir / "bigpack.zip")

    # 4. Write _headers and landing page index.html
    (out_dir / "_headers").write_text(render_headers(), encoding="utf-8", newline="\n")
    (out_dir / "404.html").write_text(
        "<!doctype html><html lang='zh-CN'><meta charset='utf-8'><title>404</title>"
        "<body style='background:#FFFFFF;color:#1A1D24;font-family:system-ui;padding:48px'>"
        "<h1>404 · 页面不存在</h1><p><a style='color:#0077CC' href='/'>返回下载页</a></p></body></html>\n",
        encoding="utf-8",
        newline="\n",
    )

    (out_dir / "index.html").write_text(render_index_html(meta), encoding="utf-8", newline="\n")

    # 5. Enforce Cloudflare 25 MiB / 20,000 file gates
    file_count, total_bytes, (largest_rel, largest_sz) = enforce_static_limits(out_dir)
    print(
        f"[GATE OK] {file_count} files, {total_bytes / 1024 / 1024:.2f} MiB total, "
        f"largest={largest_rel} ({largest_sz / 1024 / 1024:.2f} MiB < 25 MiB)"
    )
    print(f"[SITE] Ready for Cloudflare deployment at https://{domain}/")
    return 0


def Path_from_group(group: str) -> pathlib.Path:
    return pathlib.Path(*group.split("."))


if __name__ == "__main__":
    sys.exit(main())
