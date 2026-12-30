#!/usr/bin/env python3
"""Build Cloudflare static distribution site (dist/) for Hex BigPack + unsup v1.3.0."""

from __future__ import annotations

import argparse
import datetime as dt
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
        "background=140F1E",
        "title=F2EEFB",
        "subtitle=B6A8CF",
        "progress=A855F7",
        "progress_track=2D243F",
        "dialog=F2EEFB",
        "button=7E22CE",
        "button_text=FAF5FF",
        "question=C084FC",
        "info=60A5FA",
        "warning=FBBF24",
        "error=F87171",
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


def render_index_html(
    meta: dict[str, object],
    *,
    total_mods: int,
    modrinth_count: int,
    local_count: int,
    client_only_count: int,
    server_only_count: int,
    updated_at: str,
) -> str:
    # Constraint brief (Refactoring UI):
    # - Tokens: obsidian-violet canvas (#0f0c16), surface (#181322), inset (#0b0910),
    #   amethyst CTA (#7e22ce, text #faf5ff, contrast > 6.5:1), text ramp (#f2eefb / #b6a8cf / #9b8cb8).
    # - Weights: 400 and 600 only. Measure <= 65ch. One primary CTA (mrpack bootstrap).
    # - Zero external CDN dependencies for reliable China loading.
    name = html.escape(str(meta["pack_name"]))
    version = html.escape(str(meta["pack_version"]))
    mc = html.escape(str(meta["mc"]))
    loader = html.escape(str(meta["fabric_loader"]))
    hex_ver = html.escape(str(meta["hexcasting"]))
    domain = html.escape(str(meta["pack_domain"]))
    pack_url = f"https://{domain}/pack/pack.toml"
    jvm_arg = "-javaagent:unsup.jar"

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name} · 自动更新引导</title>
  <style>
    :root {{
      --bg: #0f0c16;
      --surface: #181322;
      --inset: #0b0910;
      --border: #2d243f;
      --border-strong: #433560;
      --text: #f2eefb;
      --text-2: #b6a8cf;
      --text-3: #9b8cb8;
      --primary: #7e22ce;
      --primary-hover: #9333ea;
      --primary-text: #faf5ff;
      --accent: #c084fc;
      --accent-soft: rgba(168, 85, 247, 0.14);
      --ok: #4ade80;
      --warn-bg: rgba(251, 191, 36, 0.08);
      --warn-border: rgba(251, 191, 36, 0.35);
      --warn-text: #fde68a;
      --radius: 10px;
      --font-sans: system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
      --font-mono: ui-monospace, "Cascadia Code", "JetBrains Mono", Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--text);
      font-family: var(--font-sans);
      font-size: 16px;
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }}
    .wrap {{
      max-width: 820px;
      margin: 0 auto;
      padding: 48px 20px 72px;
    }}
    .badge {{
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      background: var(--accent-soft);
      border: 1px solid var(--border-strong);
      color: var(--accent);
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.02em;
    }}
    h1 {{
      margin: 16px 0 12px;
      font-size: 32px;
      line-height: 1.2;
      font-weight: 600;
      letter-spacing: -0.02em;
    }}
    .lead {{
      margin: 0 0 28px;
      color: var(--text-2);
      max-width: 60ch;
    }}
    .actions {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 16px;
    }}
    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      min-height: 44px;
      padding: 0 18px;
      border-radius: 8px;
      border: 1px solid transparent;
      font-family: inherit;
      font-size: 15px;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
      transition: background 0.15s ease, border-color 0.15s ease;
    }}
    .btn:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }}
    .btn-primary {{
      background: var(--primary);
      color: var(--primary-text);
      box-shadow: 0 1px 0 rgba(255,255,255,0.12) inset, 0 6px 16px rgba(0,0,0,0.35);
    }}
    .btn-primary:hover {{
      background: var(--primary-hover);
    }}
    .btn-secondary {{
      background: var(--surface);
      color: var(--text);
      border-color: var(--border-strong);
    }}
    .btn-secondary:hover {{
      background: #211a30;
    }}
    .sublinks {{
      display: flex;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 36px;
      font-size: 14px;
      color: var(--text-3);
    }}
    .sublinks a {{
      color: var(--text-2);
      text-decoration: underline;
      text-underline-offset: 3px;
    }}
    .sublinks a:hover {{
      color: var(--text);
    }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 12px;
      margin-bottom: 40px;
    }}
    .stat {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px 16px;
    }}
    .stat-label {{
      font-size: 12px;
      color: var(--text-3);
      margin-bottom: 4px;
    }}
    .stat-value {{
      font-size: 16px;
      font-weight: 600;
      color: var(--text);
      font-variant-numeric: tabular-nums;
    }}
    h2 {{
      margin: 36px 0 12px;
      font-size: 20px;
      font-weight: 600;
      line-height: 1.3;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px 22px;
      margin-bottom: 16px;
    }}
    .card h3 {{
      margin: 0 0 10px;
      font-size: 16px;
      font-weight: 600;
    }}
    .card ol {{
      margin: 0;
      padding-left: 20px;
      color: var(--text-2);
    }}
    .card li {{
      margin-bottom: 8px;
    }}
    .card li:last-child {{
      margin-bottom: 0;
    }}
    .copy-row {{
      display: flex;
      flex-wrap: wrap;
      align-items: stretch;
      gap: 8px;
      margin: 12px 0 6px;
    }}
    code.block, pre.block {{
      margin: 0;
      background: var(--inset);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 14px;
      font-family: var(--font-mono);
      font-size: 14px;
      color: var(--text);
      overflow-x: auto;
    }}
    code.block {{
      flex: 1;
      min-width: 220px;
      display: flex;
      align-items: center;
    }}
    code.inline {{
      background: var(--inset);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 1px 6px;
      font-family: var(--font-mono);
      font-size: 0.9em;
      color: var(--text);
    }}
    .copy-btn {{
      min-height: 40px;
      padding: 0 14px;
      border-radius: 8px;
      border: 1px solid var(--border-strong);
      background: #211a30;
      color: var(--text);
      font-family: inherit;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }}
    .copy-btn:hover {{ background: #2b223e; }}
    .copy-btn[data-copied="true"] {{
      border-color: var(--ok);
      color: var(--ok);
    }}
    .callout {{
      background: var(--warn-bg);
      border: 1px solid var(--warn-border);
      border-radius: var(--radius);
      padding: 14px 16px;
      color: var(--warn-text);
      font-size: 14px;
      margin-top: 16px;
    }}
    .callout strong {{ color: #fef3c7; }}
    footer {{
      margin-top: 48px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
      color: var(--text-3);
      font-size: 13px;
    }}
    footer a {{
      color: var(--text-2);
    }}
    @media (max-width: 520px) {{
      .wrap {{ padding: 32px 16px 56px; }}
      h1 {{ font-size: 26px; }}
      .actions .btn {{ width: 100%; }}
    }}
  </style>
</head>
<body>
  <main class="wrap">
    <span class="badge">v{version} · 自动同步版</span>
    <h1>{name}</h1>
    <p class="lead">
      基于 <strong>packwiz + unsup {UNSUP_VERSION}</strong> 的增量更新分发包。首次仅需导入几百 KB 的空壳引导包，后续启动游戏时自动对齐最新模组与默认配置，不覆盖个人 <code class="inline">options.txt</code>。
    </p>

    <div class="actions">
      <a class="btn btn-primary" href="/downloads/bigpack-bootstrap.mrpack" download>下载通用空壳包 (.mrpack)</a>
      <a class="btn btn-secondary" href="/downloads/bigpack-prism.zip" download>下载 Prism 专用包 (.zip)</a>
    </div>
    <div class="sublinks">
      <span>PCL2 / HMCL / Modrinth App 选通用包</span>
      <a href="/downloads/unsup.jar" download>单独下载 unsup.jar</a>
      <a href="/downloads/unsup.ini" download>单独下载 unsup.ini</a>
      <a href="/pack/pack.toml">查看 pack.toml</a>
    </div>

    <section class="stats" aria-label="整合包信息">
      <div class="stat">
        <div class="stat-label">游戏与加载器</div>
        <div class="stat-value">{mc} · Fabric {loader}</div>
      </div>
      <div class="stat">
        <div class="stat-label">咒法学核心</div>
        <div class="stat-value">Hex Casting {hex_ver}</div>
      </div>
      <div class="stat">
        <div class="stat-label">模组总数</div>
        <div class="stat-value">{total_mods}（{modrinth_count} 远程 + {local_count} 托管）</div>
      </div>
      <div class="stat">
        <div class="stat-label">清单更新时间</div>
        <div class="stat-value">{updated_at}</div>
      </div>
    </section>

    <h2>客户端安装步骤</h2>

    <div class="card">
      <h3>PCL2 / HMCL / Modrinth App</h3>
      <ol>
        <li>点击上方按钮下载 <code class="inline">bigpack-bootstrap.mrpack</code>，拖入启动器安装并确认已开启<strong>版本隔离</strong>。</li>
        <li>打开该版本的「版本设置 → JVM 参数」，粘贴下方参数（注意前面有空格与现有参数隔开）：</li>
      </ol>
      <div class="copy-row">
        <code class="block" id="jvm-arg">{jvm_arg}</code>
        <button class="copy-btn" type="button" data-copy="{jvm_arg}">复制 JVM 参数</button>
      </div>
      <ol start="3">
        <li>正常启动游戏，等待 unsup 自动下载全部模组与配置即可进服；以后更新只需重启游戏。</li>
      </ol>
    </div>

    <div class="card">
      <h3>Prism Launcher</h3>
      <ol>
        <li>下载 <code class="inline">bigpack-prism.zip</code>，直接拖入 Prism 导入。</li>
        <li>已内置 <code class="inline">diy.y2k.unsup.json</code> 组件与自托管源，无需手动添加 JVM 参数，启动即可自动同步。</li>
      </ol>
    </div>

    <div class="callout">
      <strong>排错提示：找不到 unsup.jar？</strong><br>
      最常见原因是 PCL2 / HMCL 未开启<strong>版本隔离</strong>，导致启动器工作目录仍在 <code class="inline">.minecraft/</code>，而空壳包文件被放到了 <code class="inline">.minecraft/versions/&lt;版本名&gt;/</code>。请开启版本隔离（或确认 <code class="inline">unsup.jar</code> 与 <code class="inline">unsup.ini</code> 位于当前实例的启动目录）。
    </div>

    <h2>服务端接入</h2>
    <div class="card">
      <h3>使用同一份 pack.toml 对齐双端</h3>
      <p style="margin:0 0 10px;color:var(--text-2);font-size:14px;">
        清单已区分端侧（当前含 {client_only_count} 个纯客户端模组与 {server_only_count} 个纯服务端模组），<code class="inline">preset=minecraft</code> 会在服务端自动跳过客户端模组并识别 <code class="inline">nogui</code>。
      </p>
      <pre class="block">java -javaagent:unsup.jar -jar fabric-server-launch.jar nogui</pre>
      <div class="copy-row" style="margin-top:10px;">
        <code class="block">{pack_url}</code>
        <button class="copy-btn" type="button" data-copy="{pack_url}">复制清单地址</button>
      </div>
    </div>

    <footer>
      更新源由 GitHub Actions 自动校验并发布至 <code class="inline">{domain}</code>（单文件门禁 &lt; 25 MiB）。
      如遇模组冲突或拉取失败，请在 <a href="https://github.com/xm1221/Big-Package-about-HexMods-by-xm1221/issues">GitHub Issues</a> 反馈。
    </footer>
  </main>

  <script>
    for (const btn of document.querySelectorAll('[data-copy]')) {{
      btn.addEventListener('click', async () => {{
        const text = btn.getAttribute('data-copy');
        const original = btn.textContent;
        try {{
          await navigator.clipboard.writeText(text);
        }} catch {{
          const ta = document.createElement('textarea');
          ta.value = text;
          ta.style.position = 'fixed';
          ta.style.opacity = '0';
          document.body.appendChild(ta);
          ta.select();
          document.execCommand('copy');
          document.body.removeChild(ta);
        }}
        btn.textContent = '已复制';
        btn.dataset.copied = 'true';
        setTimeout(() => {{
          btn.textContent = original;
          delete btn.dataset.copied;
        }}, 1600);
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
    build_bootstrap_mrpack(meta, unsup_jar, unsup_ini, downloads_dir / "bigpack-bootstrap.mrpack")
    build_prism_zip(meta, unsup_ini, downloads_dir / "bigpack-prism.zip")

    # 4. Write _headers and landing page index.html
    (out_dir / "_headers").write_text(render_headers(), encoding="utf-8", newline="\n")
    (out_dir / "404.html").write_text(
        "<!doctype html><html lang='zh-CN'><meta charset='utf-8'><title>404</title>"
        "<body style='background:#0f0c16;color:#f2eefb;font-family:system-ui;padding:48px'>"
        "<h1>404 · 页面不存在</h1><p><a style='color:#c084fc' href='/'>返回下载引导页</a></p></body></html>\n",
        encoding="utf-8",
        newline="\n",
    )

    active = [e for e in mods.values() if e.get("status") == "active"]
    modrinth_count = sum(1 for e in active if e.get("source") == "modrinth")
    local_count = sum(1 for e in active if e.get("source") in ("local", "override-temp"))
    client_only_count = sum(1 for e in active if e.get("side") == "client")
    server_only_count = sum(1 for e in active if e.get("side") == "server")
    updated_at = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")

    (out_dir / "index.html").write_text(
        render_index_html(
            meta,
            total_mods=len(active),
            modrinth_count=modrinth_count,
            local_count=local_count,
            client_only_count=client_only_count,
            server_only_count=server_only_count,
            updated_at=updated_at,
        ),
        encoding="utf-8",
        newline="\n",
    )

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
