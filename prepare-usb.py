"""Copy an installed native SACI and its selected model into a new portable USB folder.

Supports single-OS kits (`--binary`) and universal cross-OS USB sticks
(`--macos-arm64`, `--macos-x64`, `--linux-x64`, `--linux-arm64`, `--windows-x64`)
where all operating systems share one copy of the GGUF model, `latent_basis.bin`,
and installed expert packages. Checkpoints can disclose learned token sequences.
Review the selected experts and bundled tools before sharing a drive.
"""

import argparse
import json
import os
from pathlib import Path, PureWindowsPath
import platform
import shutil
import subprocess
import tempfile


PLATFORM_SPECS = {
    "macos-arm64": ("bin/macos-arm64/saci", False),
    "macos-x64": ("bin/macos-x64/saci", False),
    "linux-x64": ("bin/linux-x64/saci", False),
    "linux-arm64": ("bin/linux-arm64/saci", False),
    "android-arm64": ("bin/android-arm64/saci", False),
    "windows-x64": ("bin/windows-x64/saci.exe", True),
}


def host_platform_key():
    sys_name = platform.system().lower()
    mach = platform.machine().lower()
    if sys_name == "darwin":
        return "macos-arm64" if mach in ("arm64", "aarch64") else "macos-x64"
    if sys_name == "linux":
        if os.environ.get("TERMUX_VERSION") or Path("/system/bin/app_process").exists():
            return "android-arm64"
        return "linux-arm64" if mach in ("arm64", "aarch64") else "linux-x64"
    if sys_name == "windows" or os.name == "nt":
        return "windows-x64"
    return None


UNIX_LAUNCHER = """#!/bin/sh
set -eu
root=$(CDPATH= cd -P -- "$(dirname -- "$0")" && pwd -P)
export SACI_HOME="$root/data" SACI_PORTABLE_ROOT="$root"
export SACI_OFFLINE=1 SACI_NO_UPDATE_CHECK=1 SACI_NO_DOWNLOAD=1
export SACI_NO_DAILY=1 SACI_LEARN_TRAIN=0
unset SACI_TEACHER SACI_SV_DISTILL
os_name=$(uname -s)
arch_name=$(uname -m)
plat=""
case "$os_name:$arch_name" in
  Darwin:arm64|Darwin:aarch64) plat="macos-arm64" ;;
  Darwin:x86_64)               plat="macos-x64" ;;
  Linux:x86_64|Linux:amd64)    plat="linux-x64" ;;
  Linux:aarch64|Linux:arm64)
    if [ -n "${TERMUX_VERSION:-}" ] || [ -e /system/bin/app_process ]; then
      plat="android-arm64"
    else
      plat="linux-arm64"
    fi
    ;;
esac
bin=""
if [ -n "$plat" ] && [ -x "$root/bin/$plat/saci" ]; then
  bin="$root/bin/$plat/saci"
elif [ -x "$root/bin/saci" ]; then
  bin="$root/bin/saci"
else
  echo "SACI binary for $os_name/$arch_name ($plat) is not bundled on this USB drive." >&2
  echo "Bundled platforms under $root/bin:" >&2
  ls -1 "$root/bin" >&2 || true
  exit 1
fi
cd "$root/work"
exec "$bin" "$@"
"""

WINDOWS_LAUNCHER = r"""@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "SACI_HOME=%~dp0data"
set "SACI_PORTABLE_ROOT=%~dp0"
set "SACI_OFFLINE=1"
set "SACI_NO_UPDATE_CHECK=1"
set "SACI_NO_DOWNLOAD=1"
set "SACI_NO_DAILY=1"
set "SACI_LEARN_TRAIN=0"
set "SACI_TEACHER="
set "SACI_SV_DISTILL="
set "SACI_BIN=%~dp0bin\windows-x64\saci.exe"
if not exist "%SACI_BIN%" set "SACI_BIN=%~dp0bin\saci.exe"
if not exist "%SACI_BIN%" (
    echo SACI Windows binary was not bundled on this USB drive.
    exit /b 1
)
pushd "%~dp0work" || exit /b 1
"%SACI_BIN%" %*
set "saci_status=%errorlevel%"
popd
exit /b %saci_status%
"""


def package_files(home, model, binary, platform_binaries=None):
    package = home / "models" / model
    target = Path("data", "models", model)
    files = {}
    if platform_binaries:
        for plat, bin_path in sorted(platform_binaries.items()):
            if plat not in PLATFORM_SPECS:
                raise ValueError(f"Unsupported platform key: {plat}")
            rel, _is_win = PLATFORM_SPECS[plat]
            files[Path(rel)] = Path(bin_path)
    else:
        files[Path("bin", "saci.exe" if os.name == "nt" else "saci")] = binary
    for name in ("model.gguf", "selector.safetensors", "saci.json"):
        files[target / name] = package / name
    for name in ("reader.lora.gguf", "reader_update.json", "latent_basis.bin", "COMPRESSION.md",
                 "abliteration.json", "no_refusal_gate.json", "LICENSE-QWEN", "LICENSE.md", "NOTICE.md"):
        if (package / name).exists():
            files[target / name] = package / name
    store = package / "sv_store"
    if store.is_dir():
        for name in ("keys.npy", "vids.npy", "vps.npy", "proj.npy"):
            files[target / "sv_store" / name] = store / name
        if (store / "config.json").is_file():
            files[target / "sv_store" / "config.json"] = store / "config.json"
    search_dirs = [binary.parent] if binary else []
    if platform_binaries:
        search_dirs.extend(Path(p).parent for p in platform_binaries.values())
    search_dirs.extend([home / "bin", package])
    for name in ("LICENSE.md", "NOTICE.md"):
        for folder in search_dirs:
            if (folder / name).is_file():
                files[Path("bin", name)] = folder / name
                break
        else:
            raise ValueError(f"Missing {name} from the SACI release. Extract the full release archive.")
    for source in files.values():
        if not source.is_file() or source.stat().st_size == 0:
            raise ValueError(f"Missing or empty file: {source}. Check the installation with saci doctor.")
    # Include enabled specialists for this decoder and their verified companion files.
    # Never copies personal history/sessions/journal/learned_from.jsonl.
    installed_root = home / "experts" / "installed"
    if installed_root.is_dir():
        for exp_dir in sorted(installed_root.iterdir()):
            if exp_dir.is_symlink() or not exp_dir.is_dir() or (exp_dir / "disabled").exists():
                continue
            receipt_path = exp_dir / "expert.json"
            if receipt_path.is_symlink() or not receipt_path.is_file():
                continue
            try:
                rec = json.loads(receipt_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            head = rec if rec.get("kind") == "srd" else rec.get("output")
            if rec.get("base_model") != model and not (
                    rec.get("base_model") == "any" and head and head.get("base_model") == model):
                continue
            allowed = None
            if head:
                allowed = {"expert.json", "checkpoint.json", "probes.json", "expert.srd"}
                allowed.update(rec.get("companion_sha256", {}))
                present = {item.name for item in exp_dir.iterdir() if item.is_file() and not item.is_symlink()}
                if not allowed <= present:
                    raise ValueError(f"Incomplete expert checkpoint in {exp_dir.name}")
            rel_exp = Path("data", "experts", "installed", exp_dir.name)
            for item in sorted(exp_dir.iterdir()):
                if item.is_symlink() or (allowed is not None and item.name not in allowed):
                    continue
                if item.is_file() and item.name != "learned_from.jsonl" and item.stat().st_size > 0:
                    files[rel_exp / item.name] = item
    return files


def prepare(destination, home, model, binary, extra_experts=None, platform_binaries=None):
    if os.path.lexists(destination):
        raise ValueError(f"Choose a new folder. {destination} already exists.")
    if not destination.parent.is_dir():
        raise ValueError(f"Mount the drive or create the parent folder first: {destination.parent}")
    if model is None:
        settings = home / "settings.json"
        saved = json.loads(settings.read_text(encoding="utf-8")) if settings.exists() else {}
        if not isinstance(saved, dict):
            raise ValueError(f"Expected an object in {settings}, or select a package with --model.")
        model = saved.get("model") or "saci-4b-base"
    if not isinstance(model, str) or not model or model in (".", "..") or PureWindowsPath(model).name != model:
        raise ValueError("Choose the name of an installed model under SACI_HOME/models.")
    plat_map = dict(platform_binaries or {})
    if plat_map and binary is not None:
        hk = host_platform_key()
        if hk and hk not in plat_map and binary.is_file():
            plat_map[hk] = binary
    files = package_files(home, model, binary, platform_binaries=plat_map or None)
    size = sum(p.stat().st_size for p in files.values())
    if shutil.disk_usage(destination.parent).free < size:
        raise ValueError(f"The package needs {size:,} free bytes on {destination.parent}.")

    # Build beside the destination so a failed or interrupted copy cannot be launched as a finished kit.
    with tempfile.TemporaryDirectory(prefix=".saci-usb-", dir=destination.parent) as staging:
        root = Path(staging) / "SACI"
        print(f"Copying {model} and SACI ({size:,} bytes) ...", flush=True)
        for relative, source in files.items():
            output = root / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, output)  # materialize linked weights on the drive
        (root / "data" / "settings.json").write_text(json.dumps({"model": model}), encoding="utf-8")
        (root / "work").mkdir()

        has_unix = (not plat_map and os.name != "nt") or any(not PLATFORM_SPECS[p][1] for p in plat_map)
        has_win = (not plat_map and os.name == "nt") or any(PLATFORM_SPECS[p][1] for p in plat_map)

        if has_win:
            win_launcher = root / "saci.cmd"
            win_launcher.write_bytes(WINDOWS_LAUNCHER.replace("\n", "\r\n").encode("ascii"))
        if has_unix:
            unix_launcher = root / "saci.sh"
            unix_launcher.write_text(UNIX_LAUNCHER, encoding="utf-8")
            unix_launcher.chmod(0o755)
            for rel, _src in files.items():
                if rel.parts[0] == "bin" and rel.name == "saci":
                    (root / rel).chmod(0o755)

        host_key = host_platform_key()
        if plat_map:
            if host_key and host_key in plat_map:
                executable = root / PLATFORM_SPECS[host_key][0]
            else:
                executable = None
        else:
            executable = root / "bin" / ("saci.exe" if os.name == "nt" else "saci")

        launcher = root / ("saci.cmd" if os.name == "nt" else "saci.sh")
        if executable is not None:
            for exp_src in (extra_experts or ()):
                add_res = subprocess.run(
                    [str(executable), "--model", model, "expert", "add", str(Path(exp_src).expanduser().resolve())],
                    cwd=root / "work",
                    env=dict(os.environ, SACI_HOME=str(root / "data"), SACI_OFFLINE="1", SACI_NO_DOWNLOAD="1"),
                    capture_output=True, text=True, errors="replace",
                )
                if add_res.returncode:
                    raise ValueError(f"Could not bundle expert {exp_src} onto USB: {add_res.stderr.strip() or add_res.stdout.strip()}")
            result = subprocess.run([str(executable), "doctor"], cwd=root / "work",
                                    env=dict(os.environ, SACI_HOME=str(root / "data")),
                                    capture_output=True, text=True, errors="replace")
            if result.returncode:
                status = f"0x{result.returncode & 0xffffffff:08X}" if os.name == "nt" else str(result.returncode)
                raise ValueError(f"The copied program failed its doctor check (exit {status}). "
                                 f"Check the OS and runtime requirements.\n{result.stderr.strip() or result.stdout.strip()}")
            if not any(line.split() == ["backend", "llama.cpp", "(native)"] for line in result.stdout.splitlines()):
                raise ValueError("The copied program did not report a native llama.cpp reader. "
                                 "Use a native SACI release for this computer.")
        elif extra_experts:
            raise ValueError("Cannot run `--expert` installation without a host-OS binary in the universal kit.")
        if os.path.lexists(destination):
            raise ValueError(f"Another copy already created {destination}.")
        root.rename(destination)
    print(f"Ready. Launch {destination / launcher.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new folder on the drive, e.g. /Volumes/FIELD/SACI")
    parser.add_argument("--model", help="installed package to copy (default: the selected model)")
    parser.add_argument("--binary", type=Path, help="native SACI executable (default: SACI_HOME/bin/saci)")
    parser.add_argument("--macos-arm64", type=Path, help="bundle macOS Apple Silicon binary (bin/macos-arm64/saci)")
    parser.add_argument("--macos-x64", type=Path, help="bundle macOS Intel binary (bin/macos-x64/saci)")
    parser.add_argument("--linux-x64", type=Path, help="bundle Linux x86_64 binary (bin/linux-x64/saci)")
    parser.add_argument("--linux-arm64", type=Path, help="bundle Linux ARM64 binary (bin/linux-arm64/saci)")
    parser.add_argument("--android-arm64", type=Path, help="bundle Android ARM64 Termux/USB-OTG binary (bin/android-arm64/saci)")
    parser.add_argument("--windows-x64", type=Path, help="bundle Windows x86_64 binary (bin/windows-x64/saci.exe)")
    parser.add_argument("--expert", action="append", default=[], help="extra trusted expert folder or .tar.gz to install onto the USB drive (repeatable)")
    args = parser.parse_args()
    home = Path(os.environ.get("SACI_HOME") or Path.home() / ".saci").expanduser().resolve()
    plat_bins = {}
    for key in PLATFORM_SPECS:
        val = getattr(args, key.replace("-", "_"))
        if val is not None:
            plat_bins[key] = val.expanduser().absolute()
    binary = (args.binary or home / "bin" / ("saci.exe" if os.name == "nt" else "saci")).expanduser().absolute()
    try:
        prepare(args.destination.expanduser().absolute(), home, args.model, binary, args.expert, platform_binaries=plat_bins or None)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not prepare SACI: {error}\n")


if __name__ == "__main__":
    main()
