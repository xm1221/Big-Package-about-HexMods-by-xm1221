#!/usr/bin/env python3
"""Headless Fabric server smoke test for Hex BigPack v2."""

from __future__ import annotations

import argparse
import pathlib
import shutil
import subprocess
import sys
import time
import zipfile

from build import build_server_zip, select_mods
from pack_lib import (
    CACHE_DIR,
    REPO_ROOT,
    VALID_LAYERS,
    http_download,
    http_get_json,
    load_layers,
    load_lock,
)

FATAL_MARKERS = (
    "Incompatible mods found",
    "A mod crashed",
    "Minecraft Crash Report",
    "Encountered an exception while initializing",
    "Failed to start the minecraft server",
)


def fetch_fabric_server_launcher(mc: str, loader: str) -> pathlib.Path:
    cached = CACHE_DIR / f"fabric-server-{mc}-{loader}.jar"
    if cached.exists() and cached.stat().st_size > 100_000:
        return cached
    installers = http_get_json("https://meta.fabricmc.net/v2/versions/installer")
    stable_installer = next((i["version"] for i in installers if i.get("stable")), installers[0]["version"])
    url = f"https://meta.fabricmc.net/v2/versions/loader/{mc}/{loader}/{stable_installer}/server/jar"
    print(f"[SMOKE] Downloading Fabric server launcher ({mc} / {loader} / installer {stable_installer})...")
    http_download(url, cached, timeout=120)
    return cached


def main() -> int:
    parser = argparse.ArgumentParser(description="Run headless Fabric server boot smoke test")
    parser.add_argument("--java", default="java", help="Path to Java 17 executable")
    parser.add_argument("--layers", help="Comma-separated layers subset")
    parser.add_argument(
        "--skip-blocked",
        action="store_true",
        default=True,
        help="Skip mods blocked by pending-publish/pending-author dependencies (default: true)",
    )
    parser.add_argument("--no-skip-blocked", dest="skip_blocked", action="store_false")
    parser.add_argument("--timeout", type=int, default=180, help="Startup timeout in seconds")
    args = parser.parse_args()

    meta, mods = load_layers()
    lock_mods = load_lock().get("mods", {})
    layers_filter = {x.strip() for x in args.layers.split(",") if x.strip()} if args.layers else None
    if layers_filter and (layers_filter - set(VALID_LAYERS)):
        print(f"Invalid layers: {sorted(layers_filter - set(VALID_LAYERS))}", file=sys.stderr)
        return 2

    smoke_dir = REPO_ROOT / ".smoke-tmp"
    if smoke_dir.exists():
        shutil.rmtree(smoke_dir)
    smoke_dir.mkdir(parents=True)

    selected = select_mods(mods, layers_filter, args.skip_blocked)
    include_global_packs = layers_filter is None or "L4" in layers_filter
    server_zip = smoke_dir / "server.zip"
    build_server_zip(meta, selected, lock_mods, server_zip, download_jars=True, include_global_packs=include_global_packs)

    with zipfile.ZipFile(server_zip) as zin:
        zin.extractall(smoke_dir)

    launcher_jar = fetch_fabric_server_launcher(meta["mc"], meta["fabric_loader"])
    target_launcher = smoke_dir / "fabric-server-launch.jar"
    shutil.copy2(launcher_jar, target_launcher)

    (smoke_dir / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    (smoke_dir / "server.properties").write_text(
        "\n".join([
            "online-mode=false",
            "max-tick-time=-1",
            "level-type=minecraft\\:flat",
            "spawn-protection=0",
            "motd=Hex BigPack Smoke Test",
        ]) + "\n",
        encoding="utf-8",
    )

    cmd = [args.java, "-Xmx2G", "-Xms1G", "-jar", str(target_launcher), "nogui"]
    print(f"[SMOKE] Launching: {' '.join(cmd)}")
    proc = subprocess.Popen(
        cmd,
        cwd=smoke_dir,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
    )

    started = False
    fatal_hit: str | None = None
    deadline = time.monotonic() + args.timeout

    assert proc.stdout is not None
    while True:
        if time.monotonic() > deadline and not started:
            proc.kill()
            print(f"[SMOKE] TIMEOUT after {args.timeout}s", file=sys.stderr)
            return 1
        line = proc.stdout.readline()
        if not line:
            if proc.poll() is not None:
                break
            time.sleep(0.05)
            continue
        sys.stdout.write(line)
        if any(marker in line for marker in FATAL_MARKERS):
            fatal_hit = line.strip()
        if "Done (" in line and "For help, type" in line:
            started = True
            print("[SMOKE] Server reached Done state! Sending stop...")
            if proc.stdin:
                try:
                    proc.stdin.write("stop\n")
                    proc.stdin.flush()
                except OSError:
                    pass
            stop_deadline = time.monotonic() + 60
            while proc.poll() is None and time.monotonic() < stop_deadline:
                tail = proc.stdout.readline()
                if tail:
                    sys.stdout.write(tail)
                else:
                    time.sleep(0.05)
            break

    try:
        rc = proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        proc.kill()
        print("[SMOKE] Server did not exit cleanly after stop", file=sys.stderr)
        return 1

    if fatal_hit or not started or rc != 0:
        print(f"[SMOKE FAILED] started={started} rc={rc} fatal={fatal_hit}", file=sys.stderr)
        return 1

    print("[SMOKE PASSED] Clean headless boot and shutdown.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
