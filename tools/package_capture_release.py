"""Promote the exact hardware-tested three-HW v2 kit to Screen Capture v0.3.3.

Only installer banners, guides and manifest metadata change. Every native tool,
extension component and license stays byte-identical to the tested kit.
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from package_capture_trial import ROOT, digest
from capture_trial_zh import translate

VERSION = "0.3.3"
NAME = f"km003c-capture-v{VERSION}-HW2.1-HW2.2-HW2.3-fw2.0.7-windows-x64.zip"
TRIAL_SHA = "71ba66768994e3a4a3584d2c90cf07ffa048c34e927db1d76bda1b465b59a917"
MANIFEST = "capture-trial-manifest.json"
EN_TRIAL = "KM003C Screen Capture / stock FW 2.0.7 / HW 2.1 / 2.2 / 2.3 - PRIVATE TRIAL 2"
ZH_TRIAL = "KM003C 屏幕截图 / 原厂 FW 2.0.7 / HW 2.1 / 2.2 / 2.3 - 内部测试版 v2"
EN_RELEASE = EN_TRIAL.replace("PRIVATE TRIAL 2", "v" + VERSION)
ZH_RELEASE = ZH_TRIAL.replace("内部测试版 v2", "v" + VERSION)
GUIDES = {
    "START-HERE.md": "docs/INSTALL-CAPTURE.md",
    "START-HERE.ja.md": "docs/INSTALL-CAPTURE-TRIAL.ja.md",
    "START-HERE.zh-CN.md": "docs/INSTALL-CAPTURE.zh-CN.md",
}


def package(trial: Path, output: Path) -> Path:
    if digest(trial.read_bytes()) != TRIAL_SHA:
        raise ValueError("Use the exact hardware-tested three-HW trial v2 ZIP")
    with ZipFile(trial) as archive:
        if archive.testzip() is not None:
            raise ValueError("Damaged trial ZIP")
        files = {name: archive.read(name) for name in archive.namelist()}
        manifest = json.loads(files.pop(MANIFEST))
        expected = {r["path"] for r in manifest["files"]}
        if set(files) != expected or len(archive.namelist()) != len(expected) + 1:
            raise ValueError("Trial inventory differs")
        for entry in manifest["files"]:
            raw = files[entry["path"]]
            if (len(raw), digest(raw)) != (entry["bytes"], entry["sha256"]):
                raise ValueError("Trial component differs")
    source = (ROOT / "windows/Install-Capture-HW22-Trial.ps1").read_text(encoding="utf-8-sig")
    if source != files["Install-Capture.ps1"].decode("utf-8-sig"):
        raise ValueError("Installer source differs from the hardware-tested kit")
    if translate(source) != files["Install-Capture.zh-CN.ps1"].decode("utf-8-sig"):
        raise ValueError("Translated source differs from the hardware-tested kit")
    for name, before, after in (("Install-Capture.ps1", EN_TRIAL, EN_RELEASE),
                                ("Install-Capture.zh-CN.ps1", ZH_TRIAL, ZH_RELEASE)):
        text = files[name].decode("utf-8-sig")
        if text.count(before) != 1:
            raise ValueError("Unexpected installer banner")
        files[name] = text.replace(before, after).encode("utf-8-sig")
    for name, source in GUIDES.items():
        text = (ROOT / source).read_text(encoding="utf-8")
        for target, repo_path in GUIDES.items():
            text = text.replace("(" + Path(repo_path).name + ")", "(" + target + ")")
        files[name] = text.encode("utf-8")
    manifest.update(distribution="release", version=VERSION,
                    hardware=["2.1", "2.2", "2.3"], capture="themes",
                    tested_trial_sha256=TRIAL_SHA)
    manifest.pop("trial", None)
    manifest["files"] = [{"path": name, "bytes": len(raw), "sha256": digest(raw)}
                         for name, raw in sorted(files.items())]
    files[MANIFEST] = (json.dumps(manifest, indent=2) + "\n").encode()
    output.mkdir(parents=True, exist_ok=True)
    path = output / NAME
    with ZipFile(path, "x", ZIP_DEFLATED, compresslevel=9) as archive:
        for name, raw in sorted(files.items()):
            archive.writestr(name, raw)
    path.with_suffix(".zip.sha256").write_text(
        f"{digest(path.read_bytes())}  {NAME}\n", encoding="ascii")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trial", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    print(package(**vars(parser.parse_args())))
