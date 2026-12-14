"""Copy an installed native SACI and its selected model into a new portable folder."""

import argparse
import json
import os
from pathlib import Path, PureWindowsPath
import shutil
import subprocess
import tempfile


UNIX_LAUNCHER = """#!/bin/sh
set -eu
root=$(CDPATH= cd -P -- "$(dirname -- "$0")" && pwd -P)
export SACI_HOME="$root/data" SACI_PORTABLE_ROOT="$root"
export SACI_OFFLINE=1 SACI_NO_UPDATE_CHECK=1 SACI_NO_DOWNLOAD=1
export SACI_NO_DAILY=1 SACI_LEARN_TRAIN=0
unset SACI_TEACHER SACI_SV_DISTILL
cd "$root/work"
exec "$root/bin/saci" "$@"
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
pushd "%~dp0work" || exit /b 1
"%~dp0bin\saci.exe" %*
set "saci_status=%errorlevel%"
popd
exit /b %saci_status%
"""


def package_files(home, model, binary):
    package = home / "models" / model
    target = Path("data", "models", model)
    files = {Path("bin", "saci.exe" if os.name == "nt" else "saci"): binary}
    for name in ("model.gguf", "selector.safetensors", "saci.json"):
        files[target / name] = package / name
    for name in ("reader.lora.gguf", "reader_update.json", "COMPRESSION.md",
                 "abliteration.json", "no_refusal_gate.json", "LICENSE.md", "NOTICE.md"):
        if (package / name).exists():
            files[target / name] = package / name
    store = package / "sv_store"
    if store.is_dir():
        for name in ("keys.npy", "vids.npy", "vps.npy", "proj.npy"):
            files[target / "sv_store" / name] = store / name
        if (store / "config.json").is_file():
            files[target / "sv_store" / "config.json"] = store / "config.json"
    for name in ("LICENSE.md", "NOTICE.md"):
        for folder in (binary.parent, home / "bin", package):
            if (folder / name).is_file():
                files[Path("bin", name)] = folder / name
                break
        else:
            raise ValueError(f"Missing {name} from the SACI release. Extract the full release archive.")
    for source in files.values():
        if not source.is_file() or source.stat().st_size == 0:
            raise ValueError(f"Missing or empty file: {source}. Check the installation with saci doctor.")
    return files


def prepare(destination, home, model, binary):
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
    files = package_files(home, model, binary)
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
        if os.name == "nt":
            launcher = root / "saci.cmd"
            launcher.write_bytes(WINDOWS_LAUNCHER.replace("\n", "\r\n").encode("ascii"))
            executable = root / "bin" / "saci.exe"
        else:
            launcher = root / "saci.sh"
            launcher.write_text(UNIX_LAUNCHER, encoding="utf-8")
            executable = root / "bin" / "saci"
            executable.chmod(0o755)
            launcher.chmod(0o755)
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
        if os.path.lexists(destination):
            raise ValueError(f"Another copy already created {destination}.")
        root.rename(destination)
    print(f"Ready. Launch {destination / launcher.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new folder on the drive, e.g. /Volumes/FIELD/SACI")
    parser.add_argument("--model", help="installed package to copy (default: the selected model)")
    parser.add_argument("--binary", type=Path, help="native SACI executable (default: SACI_HOME/bin/saci)")
    args = parser.parse_args()
    home = Path(os.environ.get("SACI_HOME") or Path.home() / ".saci").expanduser().resolve()
    binary = args.binary or home / "bin" / ("saci.exe" if os.name == "nt" else "saci")
    try:
        prepare(args.destination.expanduser().absolute(), home, args.model, binary.expanduser().absolute())
    except (OSError, ValueError) as error:
        parser.exit(1, f"Could not prepare SACI: {error}\n")


if __name__ == "__main__":
    main()
