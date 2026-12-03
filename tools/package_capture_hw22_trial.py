"""Package a private HW2.1/2.2/2.3 trial using the verified v0.3.2 kit."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from package_capture_trial import ROOT, digest
from capture_trial_zh import translate

NAME = "km003c-capture-HW2.1-HW2.2-HW2.3-fw2.0.7-TRIAL-v2-zh-CN-windows-x64.zip"
RELEASE_SHA = "bf5c3db8fcd76875291e80d55bf2791430c54f60a4f9f228a7208c4734bd2386"
LEGACY = {
    "counter": ("d83920d4d6d6c1605dbc41bfff6ccf0023d4321234ca1e70726b54c6faafff9e",
                "022ad0f8f2b296149bf5ead7bdf42c78d1f287136fa4146a715c8787f0ceafcc"),
    "autocap": ("e8dc29b9499331f18ec077a8c1a66ca76bdf80d5eb56c3c8a2567c734efd03b2",
                "06de002b37d90f14f151399de9ba780b772cea145161e029e9152296553add18"),
}


def package(release, executables, overlay22, counter, autocap, output):
    if digest(release.read_bytes()) != RELEASE_SHA:
        raise ValueError("Use the exact released v0.3.2 ZIP")
    with ZipFile(release) as archive:
        files = {name: archive.read(name) for name in archive.namelist()}
    files.pop("capture-trial-manifest.json")
    files["Install-Capture.ps1"] = (ROOT / "windows/Install-Capture-HW22-Trial.ps1").read_text(
        encoding="utf-8-sig").encode("utf-8-sig")
    files["Install-Capture.zh-CN.ps1"] = translate(
        files["Install-Capture.ps1"].decode("utf-8-sig")).encode("utf-8-sig")
    files["Install-zh-CN.cmd"] = files["Install.cmd"].replace(
        b"Install-Capture.ps1", b"Install-Capture.zh-CN.ps1")
    files["START-HERE.md"] = (ROOT / "hw22-trial-source/TEST-GUIDE.md").read_bytes()
    files["START-HERE.ja.md"] = (ROOT / "hw22-trial-source/TEST-GUIDE.ja.md").read_bytes()
    files["START-HERE.zh-CN.md"] = (ROOT / "hw22-trial-source/TEST-GUIDE.zh-CN.md").read_bytes()
    for name in ("km003c-backup.exe", "km003c-overlay-host.exe"):
        raw = (executables / name).read_bytes()
        if not raw.startswith(b"MZ"):
            raise ValueError(f"Missing Windows executable {name}")
        files[f"hw22/{name}"] = raw
    for name, raw in list(files.items()):
        if name.startswith("hw23/licenses/") or name in ("hw23/LICENSE", "hw23/THIRD_PARTY_NOTICES.md"):
            files[name.replace("hw23/", "hw22/", 1)] = raw
    for name in ("gate.bin", "extension.bin", "build.json"):
        files[f"hw22/legacy/unified-v1/{name}"] = files[f"hw23/overlays/screen-themes/{name}"]
        files[f"hw22/overlay/{name}"] = (overlay22 / name).read_bytes()
        files[f"hw22/legacy/screen-0.3.1/{name}"] = files[f"hw23/overlays/screen/{name}"]
    if (digest(files["hw22/overlay/gate.bin"]), digest(files["hw22/overlay/extension.bin"])) != (
        "6ed36e9de638b72d00d62de2d9d1cba23f9885fb0e632d6043d3ba1963d51997",
        "282aa6de2e5c5d6f68482efc05c5fa3d6d3ee1403c7da1aedb9678002ec9a905"):
        raise ValueError("Unapproved localized Themes components")
    for version, folder in (("counter", counter), ("autocap", autocap)):
        pair = tuple((folder / name).read_bytes() for name in ("gate.bin", "extension.bin"))
        if tuple(map(digest, pair)) != LEGACY[version]:
            raise ValueError(f"Unapproved legacy {version} build")
        for name in ("gate.bin", "extension.bin", "build.json"):
            files[f"hw22/legacy/{version}/{name}"] = (folder / name).read_bytes()
    files["capture-trial-manifest.json"] = (json.dumps({
        "schema": 1, "firmware": "2.0.7", "distribution": "private trial",
        "trial": "hw21-hw22-hw23-v2", "stock_free": True,
        "installer_languages": ["en", "zh-CN"],
        "guide_languages": ["en", "ja", "zh-CN"],
        "base_release_sha256": RELEASE_SHA,
        "files": [{"path": name, "bytes": len(raw), "sha256": digest(raw)}
                  for name, raw in sorted(files.items())]
    }, indent=2) + "\n").encode()
    output.mkdir(parents=True, exist_ok=True)
    path = output / NAME
    with ZipFile(path, "x", ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(files.items()):
            archive.writestr(name, raw)
    path.with_suffix(".zip.sha256").write_text(f"{digest(path.read_bytes())}  {NAME}\n", encoding="ascii")
    print(path)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("release", "executables", "overlay22", "counter", "autocap", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    package(**vars(parser.parse_args()))
