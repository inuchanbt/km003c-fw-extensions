"""Verify release promotion and English/Chinese launchers without accessing USB."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from package_capture_release import (TRIAL_SHA, VERSION, MANIFEST, GUIDES,
                                     EN_TRIAL, EN_RELEASE, ZH_TRIAL, ZH_RELEASE)
from package_capture_trial import digest, ROOT
from check_capture_trial import run, CMD, PS


def check(archive, trial):
    assert digest(trial.read_bytes()) == TRIAL_SHA
    assert archive.with_suffix(".zip.sha256").read_text().split() == [digest(archive.read_bytes()), archive.name]
    with ZipFile(archive) as release, ZipFile(trial) as previous:
        assert release.testzip() is None
        assert set(release.namelist()) == set(previous.namelist())
        manifest = json.loads(release.read(MANIFEST))
        assert manifest["version"] == VERSION and manifest["distribution"] == "release"
        assert manifest["tested_trial_sha256"] == TRIAL_SHA and manifest["stock_free"]
        assert set(release.namelist()) == {e["path"] for e in manifest["files"]} | {MANIFEST}
        for entry in manifest["files"]:
            raw = release.read(entry["path"])
            assert (len(raw), digest(raw)) == (entry["bytes"], entry["sha256"])
        changed = {n for n in release.namelist() if release.read(n) != previous.read(n)}
        assert changed == set(GUIDES) | {MANIFEST, "Install-Capture.ps1", "Install-Capture.zh-CN.ps1"}
        for name, before, after in (("Install-Capture.ps1", EN_TRIAL, EN_RELEASE),
                                    ("Install-Capture.zh-CN.ps1", ZH_TRIAL, ZH_RELEASE)):
            original = previous.read(name).decode("utf-8-sig")
            assert release.read(name).decode("utf-8-sig") == original.replace(before, after)
        for name, source in GUIDES.items():
            text = (ROOT / source).read_text(encoding="utf-8")
            for target, repo_path in GUIDES.items():
                text = text.replace("(" + Path(repo_path).name + ")", "(" + target + ")")
            assert release.read(name).decode("utf-8") == text
            assert "tomoca2" in text and "foxchengzi" in text
        for name in release.namelist():
            path = Path(name)
            assert not path.is_absolute() and ".." not in path.parts
            assert not name.lower().endswith((".mencrypt", ".kpd21", ".kpd22", ".bmp", ".elf", ".log"))
            if path.suffix.lower() == ".bin":
                assert path.name in ("gate.bin", "extension.bin")
        with TemporaryDirectory(prefix="KM003C release ") as tmp:
            kit = Path(tmp) / "Windows kit 日本語"
            release.extractall(kit)
            for launcher in ("Install.cmd", "Install-zh-CN.cmd"):
                run([CMD, "/d", "/c", launcher, "-CheckPackage"], cwd=kit)
            for script in ("Install-Capture.ps1", "Install-Capture.zh-CN.ps1"):
                output = run([PS, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", kit / script],
                             cwd=kit, keyboard="0\n")
                assert VERSION.encode() in output
    print("PASS exact tested native tools/components, banner-only script changes, three guides, checksums, no private firmware, English/Chinese launchers. No USB accessed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--trial", type=Path, required=True)
    check(**vars(parser.parse_args()))
